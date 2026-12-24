"""Display formatting helpers."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone

IRAQ_TZ = timezone(timedelta(hours=3))


def iraq_now() -> datetime:
    """Return current Najaf / Iraq local time (Asia/Baghdad, UTC+3) as a naive datetime."""
    return datetime.now(IRAQ_TZ).replace(tzinfo=None)


def fmt_date(d: date | datetime | None) -> str:
    return d.strftime("%Y-%m-%d") if d else "—"


def fmt_time(t: time | datetime | None) -> str:
    if not t:
        return "—"
    hour = t.hour
    period = "م" if hour >= 12 else "ص"
    h12 = hour % 12 or 12
    return f"{h12:02d}:{t.minute:02d} {period}"


def fmt_datetime(d: datetime | None) -> str:
    if not d:
        return "—"
    return f"{fmt_date(d)} {fmt_time(d)}"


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
