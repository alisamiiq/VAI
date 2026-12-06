"""Schema creation and idempotent seeding of RBAC catalogue and settings."""
from __future__ import annotations

import json

from sqlalchemy import select

from app.core.permissions import ADMIN_ROLE, ALL_PERMISSIONS, DEFAULT_ROLES, PERMISSION_DESCRIPTIONS
from app.database.engine import Database
from app.models import Permission, Role, Setting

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
}


def bootstrap(db: Database) -> None:
    """Create tables and seed reference data. Safe to run at every start."""
    db.create_schema()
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
        # One-time upgrade for existing databases: grant Professor self-service permissions
        # (strictly scoped to each professor's own subjects, sections and students).
        if "professor_self_service_v1" not in present:
            prof_role = roles.get("Professor")
            if prof_role is not None:
                have = {p.code for p in prof_role.permissions}
                for code in DEFAULT_ROLES["Professor"]["permissions"]:
                    if code not in have and code in existing:
                        prof_role.permissions.append(existing[code])
            s.add(Setting(key="professor_self_service_v1", value=json.dumps(True)))
            present.add("professor_self_service_v1")

        for key, value in DEFAULT_SETTINGS.items():
            if key not in present:
                s.add(Setting(key=key, value=json.dumps(value)))
