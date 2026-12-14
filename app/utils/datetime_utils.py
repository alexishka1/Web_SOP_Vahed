"""Timezone-aware datetime helpers standardized on Asia/Jakarta (WIB)."""

from __future__ import annotations

from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

JAKARTA_TZ = ZoneInfo("Asia/Jakarta")

_MONTHS_SHORT_ID = {
    1: "Jan",
    2: "Feb",
    3: "Mar",
    4: "Apr",
    5: "Mei",
    6: "Jun",
    7: "Jul",
    8: "Agu",
    9: "Sep",
    10: "Okt",
    11: "Nov",
    12: "Des",
}

_MONTHS_LONG_ID = {
    1: "Januari",
    2: "Februari",
    3: "Maret",
    4: "April",
    5: "Mei",
    6: "Juni",
    7: "Juli",
    8: "Agustus",
    9: "September",
    10: "Oktober",
    11: "November",
    12: "Desember",
}


def utc_now() -> datetime:
    """Return current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


def jakarta_now() -> datetime:
    """Return current timestamp in Asia/Jakarta timezone."""
    return datetime.now(JAKARTA_TZ)


def to_jakarta(dt: datetime | None) -> datetime | None:
    """Convert a datetime (naive assumed UTC, or tz-aware) to Asia/Jakarta."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(JAKARTA_TZ)


def format_datetime_id(dt: datetime | None, include_seconds: bool = False) -> str:
    """Format datetime in Indonesian readable WIB format (e.g. '14 Des 2026, 17:30 WIB')."""
    local_dt = to_jakarta(dt)
    if local_dt is None:
        return "-"
    month = _MONTHS_SHORT_ID[local_dt.month]
    time_fmt = "%H:%M:%S" if include_seconds else "%H:%M"
    return f"{local_dt.day:02d} {month} {local_dt.year}, {local_dt.strftime(time_fmt)} WIB"


def format_date_id(value: datetime | date | None) -> str:
    """Format date in full Indonesian format (e.g. '14 Desember 2026')."""
    if value is None:
        return "-"
    if isinstance(value, datetime):
        local_dt = to_jakarta(value)
        assert local_dt is not None
        value = local_dt.date()
    month = _MONTHS_LONG_ID[value.month]
    return f"{value.day:02d} {month} {value.year}"
