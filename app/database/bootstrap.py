"""Schema creation and idempotent seeding of RBAC catalogue and settings."""
from __future__ import annotations

import json

from sqlalchemy import func, select, text

from app.core.permissions import (
    ADMIN_ROLE, ALL_PERMISSIONS, CORE_SYSTEM_ROLES, DEFAULT_ROLES,
    LEGACY_PRESET_ROLES, PERMISSION_DESCRIPTIONS,
)
from app.database.engine import Database
from app.models import Permission, Role, Setting, User

DEFAULT_SETTINGS: dict[str, object] = {
    "university_name": "University",
    "college_name": "",
    "department_name": "",
    "language": "ar",
    "attendance_timing": "start",
    "late_threshold_minutes": 10,
    "auto_mark_absent": True,
    "low_attendance_threshold": 75,
    "session_timeout_minutes": 60,
    "max_login_attempts": 5,
    "lockout_minutes": 5,
    "auto_backup": True,
    "backup_retention": 10,
    "cloud_sync_url": "",
    "auto_sync": True,
    "telegram_bot_token": "",
    "telegram_webhook_secret": "",
    "telegram_admin_chat_id": "",
    "telegram_auto_send_excel": True,
}


def _ensure_excused_status_constraint(db: Database) -> None:
    """Idempotently allow 'excused' in attendance.status on pre-existing databases."""
    try:
        with db.engine.begin() as conn:
            if not db.is_sqlite:
                if db.schema:
                    conn.execute(text(f'SET LOCAL search_path TO "{db.schema}"'))
                conn.execute(text("ALTER TABLE attendance DROP CONSTRAINT IF EXISTS ck_attendance_status"))
                conn.execute(text(
                    "ALTER TABLE attendance ADD CONSTRAINT ck_attendance_status "
                    "CHECK (status IN ('present','late','absent','excused'))"
                ))
            else:
                ddl = conn.execute(
                    text("SELECT sql FROM sqlite_master WHERE type='table' AND name='attendance'")
                ).scalar()
                if ddl and "excused" not in ddl:
                    conn.execute(text("PRAGMA foreign_keys=OFF"))
                    conn.execute(text("""
                        CREATE TABLE attendance_new (
                            id INTEGER NOT NULL PRIMARY KEY,
                            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
                            lecture_id INTEGER NOT NULL REFERENCES lectures(id) ON DELETE CASCADE,
                            date DATE NOT NULL,
                            recorded_at DATETIME NOT NULL,
                            status VARCHAR(16) NOT NULL,
                            method VARCHAR(16) NOT NULL,
                            recorded_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
                            CONSTRAINT uq_attendance_student_lecture_date UNIQUE (student_id, lecture_id, date),
                            CONSTRAINT ck_attendance_status CHECK (status in ('present','late','absent','excused'))
                        )
                    """))
                    conn.execute(text(
                        "INSERT INTO attendance_new (id,student_id,lecture_id,date,recorded_at,status,method,recorded_by) "
                        "SELECT id,student_id,lecture_id,date,recorded_at,status,method,recorded_by FROM attendance"
                    ))
                    conn.execute(text("DROP TABLE attendance"))
                    conn.execute(text("ALTER TABLE attendance_new RENAME TO attendance"))
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_attendance_student_id ON attendance (student_id)"))
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_attendance_lecture_id ON attendance (lecture_id)"))
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_attendance_date_status ON attendance (date, status)"))
                    conn.execute(text("PRAGMA foreign_keys=ON"))
    except Exception as exc:
        import logging
        logging.getLogger("vai.bootstrap").warning("Excused status constraint migration skipped: %s", exc)


def _ensure_stage_and_timing_columns(db: Database) -> None:
    """Idempotently add schema evolution columns and drop legacy global unique constraints."""
    import logging
    _log = logging.getLogger("vai.bootstrap")
    stmts = [
        ("users", "university_id", "INTEGER"),
        ("users", "college_id", "INTEGER"),
        ("audit_logs", "university_id", "INTEGER"),
        ("audit_logs", "college_id", "INTEGER"),
        ("departments", "college_id", "INTEGER"),
        ("subjects", "college_id", "INTEGER"),
        ("sections", "stage", "VARCHAR(32) NOT NULL DEFAULT ''"),
        ("students", "stage", "VARCHAR(32) NOT NULL DEFAULT ''"),
        ("students", "gender", "VARCHAR(16) NOT NULL DEFAULT ''"),
        ("students", "nfc_uid", "VARCHAR(64)"),
        ("students", "face_descriptor", "TEXT"),
        ("students", "qr_payload", "VARCHAR(128)"),
        ("lectures", "attendance_timing", "VARCHAR(16) NOT NULL DEFAULT ''"),
        ("exams", "exam_type", "VARCHAR(24) NOT NULL DEFAULT 'quiz'"),
        ("exams", "exam_type_custom", "VARCHAR(80) NOT NULL DEFAULT ''"),
        ("exams", "status", "VARCHAR(24) NOT NULL DEFAULT 'scheduled'"),
        ("exams", "status_note", "VARCHAR(300) NOT NULL DEFAULT ''"),
    ]
    for tbl, col, col_def in stmts:
        try:
            with db.engine.begin() as conn:
                if not db.is_sqlite and db.schema:
                    conn.execute(text(f'SET LOCAL search_path TO "{db.schema}"'))
                if db.is_sqlite:
                    cols = {row[1] for row in conn.execute(text(f"PRAGMA table_info({tbl})")).all()}
                    if col not in cols:
                        conn.execute(text(f"ALTER TABLE {tbl} ADD COLUMN {col} {col_def}"))
                else:
                    conn.execute(text(f"ALTER TABLE {tbl} ADD COLUMN IF NOT EXISTS {col} {col_def}"))
        except Exception as exc:
            _log.warning("Schema migration skipped for %s.%s: %s", tbl, col, exc)
    if not db.is_sqlite:
        for drop_sql in (
            "ALTER TABLE departments DROP CONSTRAINT IF EXISTS departments_name_key",
            "ALTER TABLE departments DROP CONSTRAINT IF EXISTS uq_departments_name",
            "ALTER TABLE subjects DROP CONSTRAINT IF EXISTS subjects_code_key",
            "ALTER TABLE subjects DROP CONSTRAINT IF EXISTS uq_subjects_code",
        ):
            try:
                with db.engine.begin() as conn:
                    if db.schema:
                        conn.execute(text(f'SET LOCAL search_path TO "{db.schema}"'))
                    conn.execute(text(drop_sql))
            except Exception as exc:
                _log.warning("Constraint drop skipped (%s): %s", drop_sql, exc)


def bootstrap(db: Database) -> None:
    """Create tables and seed reference data. Safe to run at every start."""
    db.create_schema()
    _ensure_excused_status_constraint(db)
    _ensure_stage_and_timing_columns(db)
    with db.session() as s:
        existing = {p.code: p for p in s.scalars(select(Permission))}
        for code in ALL_PERMISSIONS:
            if code not in existing:
                perm = Permission(code=code, description=PERMISSION_DESCRIPTIONS[code])
                s.add(perm)
                existing[code] = perm
            else:
                existing[code].description = PERMISSION_DESCRIPTIONS[code]
        s.flush()

        roles = {r.name: r for r in s.scalars(select(Role))}
        for name, spec in DEFAULT_ROLES.items():
            if name in roles:
                continue
            s.add(Role(name=name, description=spec["description"], is_system=True,
                       permissions=[existing[c] for c in spec["permissions"]]))
        # The administrator role always holds every permission (prevents lock-out).
        admin = roles.get(ADMIN_ROLE)
        if admin is not None:
            admin.permissions = [existing[c] for c in ALL_PERMISSIONS]

        present = set(s.scalars(select(Setting.key)))
        # One-time cleanup: unlock/remove unused pre-added roles so the developer creates custom roles.
        if "custom_roles_clean_v1" not in present:
            for r_obj in list(s.scalars(select(Role))):
                if r_obj.name in CORE_SYSTEM_ROLES:
                    r_obj.is_system = True
                    continue
                r_obj.is_system = False
                if r_obj.name in LEGACY_PRESET_ROLES:
                    used = int(s.scalar(select(func.count(User.id)).where(User.role_id == r_obj.id)) or 0)
                    if used == 0:
                        s.delete(r_obj)
            s.add(Setting(key="custom_roles_clean_v1", value=json.dumps(True)))
            present.add("custom_roles_clean_v1")

        for key, value in DEFAULT_SETTINGS.items():
            if key not in present:
                s.add(Setting(key=key, value=json.dumps(value)))
