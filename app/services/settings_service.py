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
    "telegram_bot_token",
    "telegram_webhook_secret",
    "telegram_admin_chat_id",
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
    def scoped_key(key: str, *, college_id: int | None = None, university_id: int | None = None) -> str:
        if college_id is not None and key in COLLEGE_SCOPED_KEYS:
            return f"col:{college_id}:{key}"
        if university_id is not None and key in TELEGRAM_SCOPED_KEYS:
            return f"uni:{university_id}:{key}"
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

    def value_for_university(self, university_id: int | None, key: str) -> Any:
        cache = self._ensure_cache()
        if university_id is not None and key in TELEGRAM_SCOPED_KEYS:
            return cache.get(f"uni:{university_id}:{key}", DEFAULT_SETTINGS.get(key))
        return cache.get(key, DEFAULT_SETTINGS.get(key))

    def value(self, key: str) -> Any:
        cache = self._ensure_cache()
        if key in COLLEGE_SCOPED_KEYS:
            try:
                p = self.ctx.auth.current_principal()
            except Exception:
                p = None
            if p is not None:
                if p.college_id is not None:
                    return cache.get(f"col:{p.college_id}:{key}", DEFAULT_SETTINGS.get(key))
                if p.university_id is not None and key in TELEGRAM_SCOPED_KEYS:
                    return cache.get(f"uni:{p.university_id}:{key}", DEFAULT_SETTINGS.get(key))
        return cache.get(key, DEFAULT_SETTINGS.get(key))

    def invalidate(self) -> None:
        with self._lock:
            self._loaded_at = 0.0

    # ---- public API -----------------------------------------------------
    def get_all(self) -> dict[str, Any]:
        p = self.principal()  # any authenticated user may read
        out = {k: self.value(k) for k in _SCHEMA}
        if p.college_id is not None or p.university_id is not None:
            from app.services import scope
            with self.db.session() as s:
                uni_name, col_name = scope.tenant_institution_names(s, p, self)
            out["university_name"] = uni_name
            out["college_name"] = col_name
        if not p.has(P.MANAGE_SETTINGS):
            out["telegram_bot_token"] = ""
            out["telegram_webhook_secret"] = ""
            out["telegram_admin_chat_id"] = ""
        if not p.is_platform_developer:
            out["cloud_sync_url"] = ""
        return out

    def update(self, changes: dict[str, Any]) -> dict[str, Any]:
        p = self.authorize(P.MANAGE_SETTINGS)
        normalised = {k: self._coerce(k, v) for k, v in changes.items()}
        if not p.is_platform_developer:
            forbidden = [k for k in normalised if k in DEVELOPER_ONLY_KEYS and k not in ("university_name", "college_name")]
            if forbidden:
                raise PermissionDeniedError("platform_developer_only")
            normalised = {
                k: v for k, v in normalised.items()
                if (p.college_id is not None and k in COLLEGE_SCOPED_KEYS)
                or (p.university_id is not None and k in TELEGRAM_SCOPED_KEYS)
            }
        with self.db.session() as s:
            for key, value in normalised.items():
                db_key = self.scoped_key(key, college_id=p.college_id, university_id=p.university_id)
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
