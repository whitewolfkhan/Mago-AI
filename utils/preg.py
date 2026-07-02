"""
utils/preg.py
=============

Pregnancy-week helpers.

The patient's pregnancy week is stored once (at registration or at a check-in)
together with a timestamp. The *effective* current week is then derived from how
much real time has passed since that anchor — so the week advances on its own as
the days go by, with no background job.

Example: a mother who registered at week 10 will automatically show week 11
seven days later, week 12 after fourteen days, and so on (capped at 42).
"""

from __future__ import annotations

import datetime as _dt
from typing import Any, Dict, List, Optional

_MAX_WEEK = 42


def _parse_ts(value: Any) -> Optional[_dt.datetime]:
    """Parse a Supabase/SQLite timestamp string into a naive datetime."""
    if not value:
        return None
    if isinstance(value, _dt.datetime):
        return value.replace(tzinfo=None)
    text = str(value).strip().replace("T", " ")
    # Drop timezone suffixes and fractional seconds for a tolerant parse.
    text = text.split("+")[0].split("Z")[0].strip()
    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return _dt.datetime.strptime(text[: len(fmt) + 8], fmt)
        except ValueError:
            continue
    try:
        return _dt.datetime.fromisoformat(text)
    except Exception:
        return None


def effective_week(patient: Dict[str, Any],
                   checkins: Optional[List[Dict[str, Any]]] = None) -> int:
    """Return the auto-advanced current pregnancy week.

    The anchor is the most recent of: the latest check-in (its week + date) or
    the patient's registration (``pregnancy_week`` + ``created_at``). Weeks that
    have elapsed since that anchor are added on.

    Args:
        patient: The patient record (needs ``pregnancy_week`` and ``created_at``).
        checkins: Optional check-in list; the newest one is used as the anchor
            if it is more recent than registration.

    Returns:
        The effective current week, clamped to 1..42.
    """
    base_week = int(patient.get("pregnancy_week") or 1)
    anchor = _parse_ts(patient.get("created_at"))

    # Prefer the newest check-in as the anchor if it has a week + date.
    if checkins:
        newest = checkins[-1]
        c_ts = _parse_ts(newest.get("created_at"))
        c_week = newest.get("pregnancy_week")
        if c_ts is not None and c_week:
            anchor = c_ts
            base_week = int(c_week)

    if anchor is None:
        return max(1, min(base_week, _MAX_WEEK))

    elapsed_days = (_dt.datetime.now() - anchor).days
    weeks_passed = max(0, elapsed_days // 7)
    return max(1, min(base_week + weeks_passed, _MAX_WEEK))


def weeks_since_anchor(patient: Dict[str, Any]) -> int:
    """Return whole weeks elapsed since the patient registered."""
    anchor = _parse_ts(patient.get("created_at"))
    if anchor is None:
        return 0
    return max(0, (_dt.datetime.now() - anchor).days // 7)
