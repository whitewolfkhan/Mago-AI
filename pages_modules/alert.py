"""
pages_modules/alert.py
======================

Mago Alert — danger-sign detector.

The mother ticks any symptoms she currently has. If any critical sign is
selected, a prominent emergency banner is shown along with a one-tap route to
the referral page.
"""

from __future__ import annotations

import streamlit as st

from constants import DANGER_SIGNS, NATIONAL_EMERGENCY
from utils import session
from utils.emergency import alert_family, render_nearest_card
from utils.i18n import t
from utils.ui import bi, page_header


def render() -> None:
    """Render the Mago Alert danger-sign checklist."""
    page_header(t("alert.title"), t("alert.subtitle"))

    selected_critical: list[str] = []
    with st.form("alert_form"):
        cols = st.columns(2)
        for idx, sign in enumerate(DANGER_SIGNS):
            with cols[idx % 2]:
                checked = st.checkbox(bi(sign["label"]), key=f"sign_{sign['id']}")
            if checked and sign.get("critical"):
                selected_critical.append(bi(sign["label"]))

        submitted = st.form_submit_button(
            t("alert.check"), width='stretch', type="primary"
        )

    if not submitted:
        return

    if not selected_critical:
        st.success(f"✅ {t('alert.safe')}")
        return

    # ---- Emergency banner --------------------------------------------- #
    signs_html = "".join(f"<li>{s}</li>" for s in selected_critical)
    st.markdown(
        f"""
        <div class="mago-emergency">
            <div class="mago-emergency-title">{t('alert.danger')}</div>
            <ul class="mago-list">{signs_html}</ul>
            <div class="mago-emergency-call">
                ☎️ {t('referral.national')}:
                <b>{NATIONAL_EMERGENCY['ambulance']}</b> ·
                <b>{NATIONAL_EMERGENCY['health_line']}</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    patient = session.current_patient()
    if patient:
        # Logged-in: notify family by email + show her nearest hospital.
        reason = ", ".join(selected_critical)
        alert_family(patient, reason, t("alert.danger"))
        render_nearest_card(patient)
    else:
        # Guest: can't email family without contacts on file.
        st.info(f"🔐 {t('alert.login_for_alert')}")

    if st.button(f"🏥 {t('nav.referral')}", width='stretch'):
        st.session_state["page"] = "referral"
        st.rerun()
