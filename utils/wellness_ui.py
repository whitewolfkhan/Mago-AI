"""
utils/wellness_ui.py
====================

Shared Streamlit renderers for the wellness features (personalised
recommendations, daily health tip, daily motivation). Used by both the home
page (generic) and the patient portal (personalised to the patient's week).
"""

from __future__ import annotations

import streamlit as st

from services import wellness_service
from utils.i18n import t
from utils.ui import bi


def render_recommendations(week: int, personalised: bool = False) -> None:
    """Render the 🧠 personalised recommendation card for a pregnancy week.

    Args:
        week: Pregnancy week to base the actions on.
        personalised: When True, uses the "personalised" heading + week badge.
    """
    actions = wellness_service.recommendations(week)
    title = t("wellness.recommend") if personalised else t("wellness.recommend_generic")
    week_badge = (
        f"<span class='mago-week-pill'>{t('wellness.for_week')} {week}</span>"
        if personalised else ""
    )

    items = "".join(
        f"<div class='mago-reco-item'><span class='mago-reco-icon'>{a['icon']}</span>"
        f"<span>{bi(a)}</span></div>"
        for a in actions
    )
    st.markdown(
        f"""
        <div class="mago-card mago-reco-card">
            <div class="mago-card-title" style="justify-content:space-between;">
                <span>{title}</span>{week_badge}
            </div>
            <div class="mago-reco-list">{items}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_tip(refresh_key: str = "home") -> None:
    """Render the ❤️ daily health tip with a refresh button."""
    state_key = f"tip_{refresh_key}"
    if state_key not in st.session_state:
        st.session_state[state_key] = wellness_service.random_tip()
    tip = st.session_state[state_key]

    st.markdown(
        f"""
        <div class="mago-card mago-tip-card">
            <div class="mago-card-title">{t('wellness.tip')}</div>
            <div class="mago-tip-text">“{bi(tip)}”</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button(t("wellness.refresh"), key=f"tip_btn_{refresh_key}"):
        st.session_state[state_key] = wellness_service.random_tip()
        st.rerun()


def render_motivation() -> None:
    """Render the 🌤️ daily motivation card (stable for the day)."""
    msg = wellness_service.motivation_of_the_day()
    st.markdown(
        f"""
        <div class="mago-card mago-motivation-card">
            <div class="mago-card-title">{t('wellness.motivation')}</div>
            <div class="mago-motivation-text">{bi(msg)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
