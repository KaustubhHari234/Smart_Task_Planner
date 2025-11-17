# app/utils.py
from datetime import datetime, timedelta
from typing import Optional
import re


ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def iso_now() -> str:
    """Return current UTC time ISO string with Z."""
    return datetime.utcnow().isoformat() + "Z"


def parse_target_date(date_str: Optional[str]) -> datetime:
    """
    If date_str is a valid YYYY-MM-DD return a datetime at 00:00 UTC that day.
    If None or invalid, return two weeks from today (UTC).
    """
    if date_str and ISO_DATE_RE.match(date_str):
        return datetime.fromisoformat(date_str)
    return datetime.utcnow() + timedelta(days=14)


def clamp_min_duration(dur_days: int, minimum: int = 1) -> int:
    """Enforce minimum sensible duration in days."""
    try:
        d = int(dur_days)
    except Exception:
        return minimum
    return max(d, minimum)
