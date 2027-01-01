"""System-wide settings stored in the database (shared by all devices)."""
from __future__ import annotations

import json
import threading
import time
from typing import Any

from sqlalchemy import select

from app.core.exceptions import PermissionDeniedError, ValidationError
from app.core.permissions import P
from app.database.bootstrap import DEFAULT_SETTINGS
from app.models import College, Setting
from app.services.base import BaseService

TELEGRAM_SCOPED_KEYS: frozenset[str] = frozenset({
    "telegram_auto_send_excel",
})

COLLEGE_SCOPED_KEYS: frozenset[str] = frozenset({
    "university_name",
    "college_name",
    "department_name",
    "language",
    "attendance_timing",
    "late_threshold_minutes",
    "auto_mark_absent",
    "low_attendance_threshold",
}) | TELEGRAM_SCOPED_KEYS

DEVELOPER_ONLY_KEYS: frozenset[str] = frozenset({
    "session_timeout_minutes",
    "max_login_attempts",
    "lockout_minutes",
    "auto_backup",
    "backup_retention",
    "cloud_sync_url",
    "auto_sync",
    "telegram_bot_token",
    "telegram_webhook_secret",
    "telegram_admin_chat_id",
})

# key -> (type, min, max)
_SCHEMA: dict[str, tuple[type, float | None, float | None]] = {
    "university_name": (str, None, None),
    "college_name": (str, None, None),
    "department_name": (str, None, None),
    "language": (str, None, None),
    "attendance_timing": (str, None, None),
    "late_threshold_minutes": (int, 0, 180),
    "auto_mark_absent": (bool, None, None),
    "low_attendance_threshold": (int, 1, 100),
    "session_timeout_minutes": (int, 5, 24 * 60),
    "max_login_attempts": (int, 3, 20),
    "lockout_minutes": (int, 1, 240),
    "auto_backup": (bool, None, None),
    "backup_retention": (int, 1, 100),
    "cloud_sync_url": (str, None, None),
    "auto_sync": (bool, None, None),
    "telegram_bot_token": (str, None, None),
    "telegram_webhook_secret": (str, None, None),
    "telegram_admin_chat_id": (str, None, None),
    "telegram_auto_send_excel": (bool, None, None),
}


class SettingsService(BaseService):
    _TTL = 10.0

    def __init__(self, ctx) -> None:
        super().__init__(ctx)
        self._cache: dict[str, Any] = {}
        self._loaded_at = 0.0
        self._lock = threading.Lock()

    # ---- internal (trusted) access ------------------------------------
    @staticmethod
    def scoped_key(key: str, *, college_id: int | None = None) -> str:
        if college_id is not None and key in COLLEGE_SCOPED_KEYS:
            return f"col:{college_id}:{key}"
        return key

    def _ensure_cache(self) -> dict[str, Any]:
        with self._lock:
            if time.monotonic() - self._loaded_at > self._TTL:
                with self.db.session() as s:
                    self._cache = {row.key: json.loads(row.value) for row in s.scalars(select(Setting))}
                self._loaded_at = time.monotonic()
            return self._cache

    def raw_college_value(self, college_id: int | None, key: str) -> Any:
        """Return an explicitly saved college-scoped value, or ``None`` if unset."""
        if college_id is None:
            return None
        cache = self._ensure_cache()
        return cache.get(f"col:{college_id}:{key}")

    def value_for_college(self, college_id: int | None, key: str) -> Any:
        cache = self._ensure_cache()
        if college_id is not None and key in COLLEGE_SCOPED_KEYS:
            return cache.get(f"col:{college_id}:{key}", DEFAULT_SETTINGS.get(key))
        return cache.get(key, DEFAULT_SETTINGS.get(key))

    def value(self, key: str) -> Any:
        cache = self._ensure_cache()
        if key in COLLEGE_SCOPED_KEYS:
            try:
                p = self.ctx.auth.current_principal()
            except Exception:
                p = None
            if p is not None and p.college_id is not None:
                return cache.get(f"col:{p.college_id}:{key}", DEFAULT_SETTINGS.get(key))
        return cache.get(key, DEFAULT_SETTINGS.get(key))

    def invalidate(self) -> None:
        with self._lock:
            self._loaded_at = 0.0

    # ---- public API -----------------------------------------------------
    def get_all(self) -> dict[str, Any]:
        p = self.principal()  # any authenticated user may read
        out = {k: self.value(k) for k in _SCHEMA}
        if p.college_id is not None:
            from app.services import scope
            with self.db.session() as s:
                uni_name, col_name = scope.tenant_institution_names(s, p, self)
            out["university_name"] = uni_name
            out["college_name"] = col_name
        if not p.is_platform_developer:
            out["telegram_bot_token"] = ""
            out["telegram_webhook_secret"] = ""
            out["telegram_admin_chat_id"] = ""
            out["cloud_sync_url"] = ""
        return out

    def update(self, changes: dict[str, Any]) -> dict[str, Any]:
        p = self.authorize(P.MANAGE_SETTINGS)
        normalised = {k: self._coerce(k, v) for k, v in changes.items()}
        if not p.is_platform_developer:
            forbidden = [k for k in normalised if k in DEVELOPER_ONLY_KEYS]
            if forbidden:
                raise PermissionDeniedError("platform_developer_only")
            normalised = {
                k: v for k, v in normalised.items()
                if p.college_id is not None and k in COLLEGE_SCOPED_KEYS
            }
        with self.db.session() as s:
            for key, value in normalised.items():
                db_key = self.scoped_key(key, college_id=p.college_id)
                row = s.get(Setting, db_key)
                if row is None:
                    s.add(Setting(key=db_key, value=json.dumps(value)))
                else:
                    row.value = json.dumps(value)
            if p.college_id is not None and "college_name" in normalised:
                new_cname = str(normalised["college_name"] or "").strip()
                if new_cname:
                    col = s.get(College, p.college_id)
                    if col is not None:
                        col.name = new_cname
            self.audit(s, "settings.updated", principal=p, entity_type="settings",
                       details={"keys": sorted(normalised)})
        self.invalidate()
        return self.get_all()

    @staticmethod
    def _coerce(key: str, value: Any) -> Any:
        if key not in _SCHEMA:
            raise ValidationError(f"Unknown setting: {key}")
        typ, lo, hi = _SCHEMA[key]
        try:
            if typ is bool:
                value = bool(value)
            elif typ is int:
                value = int(value)
            else:
                value = str(value or "").strip()[:512 if key == "cloud_sync_url" else 160]
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid value for {key}.", field=key) from None
        if typ is int and ((lo is not None and value < lo) or (hi is not None and value > hi)):
            raise ValidationError(f"{key.replace('_', ' ').capitalize()} must be between {lo} and {hi}.", field=key)
        if key == "attendance_timing" and value not in ("start", "end"):
            raise ValidationError("Attendance timing must be 'start' or 'end'.", field=key)
        return value

    def cleanup_data(self, action: str) -> dict[str, int]:
        """Selectively clean up test/trial data strictly within the caller's tenant scope."""
        from sqlalchemy import and_, delete, func, or_, update
        from app.models import (
            Attendance, AuditLog, Department, DepartmentMaterial, Exam, Lecture,
            Notification, NotificationRead, PushSubscription, Role, Section,
            Student, Subject, TelegramLink, User, UserSession, section_subjects,
        )

        p = self.authorize(P.MANAGE_SETTINGS)
        act = str(action or "").strip()
        if act not in ("lectures", "faces", "notifications_audit", "reset_college"):
            raise ValidationError("Invalid cleanup action.")

        col_id = p.college_id
        deleted: dict[str, int] = {}
        with self.db.session() as s:
            if col_id is not None:
                dept_ids = list(s.scalars(select(Department.id).where(Department.college_id == col_id)))
                subj_ids = list(s.scalars(select(Subject.id).where(Subject.college_id == col_id)))
            else:
                dept_ids = list(s.scalars(select(Department.id).where(Department.college_id.is_(None))))
                subj_ids = list(s.scalars(select(Subject.id).where(Subject.college_id.is_(None))))
            sec_ids = list(s.scalars(select(Section.id).where(Section.department_id.in_(dept_ids)))) if dept_ids else []

            lec_conds = []
            if sec_ids:
                lec_conds.append(Lecture.section_id.in_(sec_ids))
            if subj_ids:
                lec_conds.append(Lecture.subject_id.in_(subj_ids))
            lec_ids = list(s.scalars(select(Lecture.id).where(or_(*lec_conds)))) if lec_conds else []

            stu_conds = []
            if dept_ids:
                stu_conds.append(Student.department_id.in_(dept_ids))
            if sec_ids:
                stu_conds.append(Student.section_id.in_(sec_ids))
            stu_ids = list(s.scalars(select(Student.id).where(or_(*stu_conds)))) if stu_conds else []

            if act == "lectures":
                att_n = int(s.execute(delete(Attendance).where(Attendance.lecture_id.in_(lec_ids))).rowcount or 0) if lec_ids else 0
                lec_n = int(s.execute(delete(Lecture).where(Lecture.id.in_(lec_ids))).rowcount or 0) if lec_ids else 0
                deleted = {"lectures": lec_n, "attendance": att_n}
                self.audit(s, "data.cleanup", principal=p, entity_type="lectures", details=deleted)

            elif act == "faces":
                face_n = int(
                    s.execute(
                        update(Student)
                        .where(Student.id.in_(stu_ids), Student.face_descriptor.is_not(None))
                        .values(face_descriptor=None)
                    ).rowcount or 0
                ) if stu_ids else 0
                deleted = {"faces": face_n}
                self.audit(s, "data.cleanup", principal=p, entity_type="faces", details=deleted)

            elif act == "notifications_audit":
                n_pred = (Notification.target_college_id == col_id) if col_id is not None else Notification.target_college_id.is_(None)
                n_ids = list(s.scalars(select(Notification.id).where(n_pred)))
                if n_ids:
                    s.execute(delete(NotificationRead).where(NotificationRead.notification_id.in_(n_ids)))
                    notif_n = int(s.execute(delete(Notification).where(Notification.id.in_(n_ids))).rowcount or 0)
                else:
                    notif_n = 0
                a_pred = (AuditLog.college_id == col_id) if col_id is not None else AuditLog.college_id.is_(None)
                audit_n = int(s.execute(delete(AuditLog).where(a_pred)).rowcount or 0)
                deleted = {"notifications": notif_n, "audit_logs": audit_n}

            elif act == "reset_college":
                att_conds = []
                if lec_ids:
                    att_conds.append(Attendance.lecture_id.in_(lec_ids))
                if stu_ids:
                    att_conds.append(Attendance.student_id.in_(stu_ids))
                att_n = int(s.execute(delete(Attendance).where(or_(*att_conds))).rowcount or 0) if att_conds else 0
                lec_n = int(s.execute(delete(Lecture).where(Lecture.id.in_(lec_ids))).rowcount or 0) if lec_ids else 0
                if sec_ids:
                    s.execute(delete(section_subjects).where(section_subjects.c.section_id.in_(sec_ids)))
                if subj_ids:
                    s.execute(delete(section_subjects).where(section_subjects.c.subject_id.in_(subj_ids)))
                mat_n = int(s.execute(delete(DepartmentMaterial).where(DepartmentMaterial.department_id.in_(dept_ids))).rowcount or 0) if dept_ids else 0
                exam_pred = (Exam.college_id == col_id) if col_id is not None else Exam.college_id.is_(None)
                exam_n = int(s.execute(delete(Exam).where(exam_pred)).rowcount or 0)
                for did in dept_ids:
                    s.execute(delete(Setting).where(or_(
                        Setting.key.like(f"sched:d:{did}:%"),
                        Setting.key.like(f"sched_img:d:{did}:%"),
                        Setting.key.like(f"sched_imgm:d:{did}:%"),
                    )))
                stu_unames = [
                    u.strip().lower()
                    for u in (s.scalars(select(Student.student_number).where(Student.id.in_(stu_ids))) if stu_ids else [])
                    if u
                ]
                stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
                if stu_unames and stu_role_id is not None:
                    u_col_pred = (User.college_id == col_id) if col_id is not None else User.college_id.is_(None)
                    stu_user_ids = list(s.scalars(select(User.id).where(and_(
                        User.role_id == stu_role_id,
                        func.lower(User.username).in_(stu_unames),
                        u_col_pred,
                    ))))
                    if stu_user_ids:
                        s.execute(delete(NotificationRead).where(NotificationRead.user_id.in_(stu_user_ids)))
                        s.execute(delete(PushSubscription).where(PushSubscription.user_id.in_(stu_user_ids)))
                        s.execute(delete(UserSession).where(UserSession.user_id.in_(stu_user_ids)))
                        s.execute(delete(TelegramLink).where(TelegramLink.user_id.in_(stu_user_ids)))
                        s.execute(delete(User).where(User.id.in_(stu_user_ids)))
                stu_n = int(s.execute(delete(Student).where(Student.id.in_(stu_ids))).rowcount or 0) if stu_ids else 0
                sec_n = int(s.execute(delete(Section).where(Section.id.in_(sec_ids))).rowcount or 0) if sec_ids else 0
                subj_n = int(s.execute(delete(Subject).where(Subject.id.in_(subj_ids))).rowcount or 0) if subj_ids else 0
                dept_n = int(s.execute(delete(Department).where(Department.id.in_(dept_ids))).rowcount or 0) if dept_ids else 0
                n_pred = (Notification.target_college_id == col_id) if col_id is not None else Notification.target_college_id.is_(None)
                n_ids = list(s.scalars(select(Notification.id).where(n_pred)))
                if n_ids:
                    s.execute(delete(NotificationRead).where(NotificationRead.notification_id.in_(n_ids)))
                    notif_n = int(s.execute(delete(Notification).where(Notification.id.in_(n_ids))).rowcount or 0)
                else:
                    notif_n = 0
                a_pred = (AuditLog.college_id == col_id) if col_id is not None else AuditLog.college_id.is_(None)
                audit_n = int(s.execute(delete(AuditLog).where(a_pred)).rowcount or 0)
                deleted = {
                    "departments": dept_n,
                    "sections": sec_n,
                    "subjects": subj_n,
                    "students": stu_n,
                    "lectures": lec_n,
                    "exams": exam_n,
                    "attendance": att_n,
                    "materials": mat_n,
                    "notifications": notif_n,
                    "audit_logs": audit_n,
                }
        self.invalidate()
        self.ctx.auth.invalidate_cache()
        return deleted
