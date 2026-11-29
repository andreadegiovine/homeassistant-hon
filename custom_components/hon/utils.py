from datetime import timedelta

from homeassistant.util import dt as dt_util


def get_datetime(date=None):
    """Datetime in the time zone configured in Home Assistant."""
    if date is None:
        return dt_util.now()
    return dt_util.as_local(date)


def minutes_until(target, now=None):
    """Minutes from now to the next occurrence of the wall-clock time "HH:MM".

    Today if still ahead, otherwise tomorrow. The difference is computed in UTC,
    so it is correct also across DST changes.
    """
    hour, minute = (int(x) for x in str(target).split(":")[:2])
    now = (now or get_datetime()).replace(second=0, microsecond=0)
    start = now.replace(hour=hour, minute=minute)
    if start <= now:
        start = (start + timedelta(days=1)).replace(hour=hour, minute=minute)
    return int((dt_util.as_utc(start) - dt_util.as_utc(now)).total_seconds() // 60)


def to_int(value, default=None):
    """int() that never raises: returns default for None / invalid values."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return default
