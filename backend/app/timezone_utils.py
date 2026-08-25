"""
All timezone-aware "local day" logic lives in this one module.

The rest of the app never touches `datetime.utcnow()` or does its own
timezone math — it calls these functions. That isolation is deliberate:
it's the single place you'd look to verify correctness, and the single
place you'd change if requirements shifted (e.g. "day starts at 4am").
"""
from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def validate_timezone(tz_name: str) -> None:
    """Raise ValueError if tz_name isn't a real IANA timezone."""
    try:
        ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        raise ValueError(f"'{tz_name}' is not a valid IANA timezone (e.g. 'Asia/Kolkata')")


def today_in_timezone(tz_name: str) -> date:
    """The user's current local calendar date, right now."""
    return datetime.now(ZoneInfo(tz_name)).date()


def is_future_local_date(target_date: date, tz_name: str) -> bool:
    """True if target_date is after the user's local 'today'."""
    return target_date > today_in_timezone(tz_name)
