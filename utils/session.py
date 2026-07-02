"""
utils/session.py
================

Session helpers for the patient care system.

Centralises the logged-in patient context, the admin-unlock flag and a small
in-memory **activity feed** that powers the admin "live monitor" (events from
the current running session only).
"""

from __future__ import annotations

import datetime as _dt
from typing import Any, Dict, List, Optional

import streamlit as st

_PATIENT_KEY = "patient"
_ADMIN_KEY = "admin_ok"
_ACTIVITY_KEY = "activity_feed"
_MAX_ACTIVITY = 100


# --------------------------------------------------------------------------- #
# Patient context
# --------------------------------------------------------------------------- #
def login_patient(patient: Dict[str, Any]) -> None:
    """Store the authenticated patient in session state."""
    st.session_state[_PATIENT_KEY] = patient


def logout_patient() -> None:
    """Clear the patient context."""
    st.session_state.pop(_PATIENT_KEY, None)


def current_patient() -> Optional[Dict[str, Any]]:
    """Return the logged-in patient, or ``None`` if browsing as guest."""
    return st.session_state.get(_PATIENT_KEY)


def is_logged_in() -> bool:
    """Return True when a patient is logged in."""
    return current_patient() is not None


def refresh_patient(patient: Dict[str, Any]) -> None:
    """Replace the stored patient record after an update."""
    if patient:
        st.session_state[_PATIENT_KEY] = patient


# --------------------------------------------------------------------------- #
# Admin gate
# --------------------------------------------------------------------------- #
def unlock_admin() -> None:
    """Mark the admin dashboard as unlocked for this session."""
    st.session_state[_ADMIN_KEY] = True


def admin_unlocked() -> bool:
    """Return True when the admin password has been entered this session."""
    return bool(st.session_state.get(_ADMIN_KEY))


# --------------------------------------------------------------------------- #
# Live activity feed (admin monitor)
# --------------------------------------------------------------------------- #
def log_activity(kind: str, detail: str) -> None:
    """Append an event to the in-session activity feed.

    Args:
        kind: Short category, e.g. ``"login"``, ``"checkin"``, ``"alert"``,
            ``"ai"``, ``"risk"``.
        detail: Human-readable description.
    """
    feed: List[Dict[str, str]] = st.session_state.setdefault(_ACTIVITY_KEY, [])
    feed.insert(
        0,
        {
            "time": _dt.datetime.now().strftime("%H:%M:%S"),
            "kind": kind,
            "detail": detail,
        },
    )
    # Keep the feed bounded.
    del feed[_MAX_ACTIVITY:]


def get_activity() -> List[Dict[str, str]]:
    """Return the current session's activity feed (newest first)."""
    return st.session_state.get(_ACTIVITY_KEY, [])
