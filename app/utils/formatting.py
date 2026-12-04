"""Display formatting helpers."""
from __future__ import annotations

from datetime import date, datetime, time


def fmt_date(d: date | datetime | None) -> str:
    return d.strftime("%Y-%m-%d") if d else "—"


def fmt_time(t: time | datetime | None) -> str:
    return t.strftime("%H:%M") if t else "—"


def fmt_datetime(d: datetime | None) -> str:
    return d.strftime("%Y-%m-%d %H:%M") if d else "—"


def fmt_percent(v: float | None, digits: int = 1) -> str:
    return "—" if v is None else f"{v:.{digits}f}%"


def rate(attended: int, expected: int) -> float | None:
    return None if expected <= 0 else round(100.0 * attended / expected, 1)


def initials(name: str) -> str:
    parts = [p for p in (name or "").split() if p]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def humanize_status(value: str | None) -> str:
    return (value or "").replace("_", " ").title()
