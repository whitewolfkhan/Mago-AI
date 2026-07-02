"""
utils/emergency.py
==================

Shared emergency-response helpers used by both the patient portal (high-risk
check-in) and the Mago Alert page (danger-sign checklist):

    * :func:`nearest_facility`     — resolve the nearest hospital for a patient.
    * :func:`alert_family`         — email the family contacts + log the alert.
    * :func:`render_nearest_card`  — show the nearest-hospital card with call link.

Keeping this in one place avoids duplicating the alert logic across pages.
"""

from __future__ import annotations

from typing import Optional

import streamlit as st

import referral_data as rd
from services import db_service as db
from services import email_service
from utils import session
from utils.i18n import get_lang, t


def nearest_facility(patient: dict) -> Optional[dict]:
    """Return the nearest facility dict for a patient, or ``None``."""
    dist = patient.get("district")
    if not dist:
        return None
    locality = patient.get("upazila") or patient.get("place") or ""
    return rd.suggest_nearest(dist, locality)


def render_nearest_card(patient: dict) -> None:
    """Render the patient's nearest healthcare facility as a card."""
    f = nearest_facility(patient)
    if not f:
        return
    lang = get_lang()
    name = f["name_bn"] if lang == "bn" else f["name"]
    upazila = f["upazila_bn"] if lang == "bn" else f["upazila"]
    st.markdown(
        f"""
        <div class="mago-card mago-referral-card" style="border-left:5px solid #E94F4F;">
            <div class="mago-card-title">🏥 {t('referral.nearest')}</div>
            <div class="mago-referral-row">
                <span class="mago-referral-label">🏥 {t('referral.hospital')}</span>
                <span class="mago-referral-value">{name}</span>
            </div>
            <div class="mago-referral-row">
                <span class="mago-referral-label">📍 {t('referral.upazila')}</span>
                <span class="mago-referral-value">{upazila}</span>
            </div>
            <div class="mago-referral-row">
                <span class="mago-referral-label">☎️ {t('referral.phone')}</span>
                <span class="mago-referral-value">
                    <a href="tel:{f['phone']}">{f['phone']}</a></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def alert_family(patient: dict, reason: str, action: str) -> None:
    """Email the patient's family contacts about an emergency and log it.

    Shows a success message if the email was sent, or an on-screen preview if
    email is not configured. Safe to call for any logged-in patient.

    Args:
        patient: The logged-in patient record.
        reason: Short reason / triggering signs.
        action: Recommended action text.
    """
    contacts = db.get_contacts(patient["id"])
    emails = [c.get("email", "") for c in contacts if c.get("email")]

    if not emails:
        st.info(f"ℹ️ {t('emergency.no_contacts')}")
        return

    facility = None
    f = nearest_facility(patient)
    if f:
        facility = f"{f['name']} — {f['upazila']} ({f['phone']})"

    subject, body = email_service.build_alert_message(
        patient["name"], reason, action, facility
    )
    result = email_service.send_emergency_email(emails, subject, body)

    db.add_alert(
        patient["id"], reason, body, ", ".join(result.recipients),
        result.delivered,
    )
    db.add_event(patient["id"], "alert", "🚨",
                 f"{t('emergency.event')}: {reason[:50]}")
    session.log_activity(
        "alert",
        f"{patient['name']}: family {'emailed' if result.delivered else 'preview'}",
    )

    if result.delivered:
        st.success(f"📧 {t('portal.family_alerted')} {', '.join(result.recipients)}")
    else:
        st.warning(f"📧 {t('portal.family_sim')}")
        with st.expander("✉️ " + subject):
            st.code(body)
