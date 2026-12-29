"""Input validation helpers shared by services."""
from __future__ import annotations

import re
from datetime import date, datetime, time

from app.core.exceptions import ValidationError

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE = re.compile(r"^\+?[0-9\s\-()]{6,20}$")


def required(value: str | None, label: str, field: str, max_len: int = 160) -> str:
    v = (value or "").strip()
    if not v:
        raise ValidationError(f"{label} is required.", field=field)
    if len(v) > max_len:
        raise ValidationError(f"{label} is too long (max {max_len}).", field=field)
    return v


def email(value: str | None) -> str | None:
    v = (value or "").strip()
    if v and not _EMAIL.match(v):
        raise ValidationError("Enter a valid email address.", field="email")
    return v or None


def phone(value: str | None) -> str | None:
    v = (value or "").strip()
    if v and not _PHONE.match(v):
        raise ValidationError("Enter a valid phone number.", field="phone")
    return v or None


def to_date(value, field: str = "date") -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError):
        raise ValidationError("Enter a valid date.", field=field) from None


def to_time(value, field: str) -> time:
    if isinstance(value, time):
        return value.replace(second=0, microsecond=0)
    try:
        return time.fromisoformat(str(value)).replace(second=0, microsecond=0)
    except (TypeError, ValueError):
        raise ValidationError("Enter a valid time.", field=field) from None


def to_int(value, label: str, field: str, *, optional: bool = False) -> int | None:
    if value in (None, "", 0) and optional:
        return None
    if isinstance(value, bool):
        raise ValidationError(f"Select a {label.lower()}.", field=field)
    if isinstance(value, float) and not value.is_integer():
        raise ValidationError(f"Select a {label.lower()}.", field=field)
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"Select a {label.lower()}.", field=field) from None
