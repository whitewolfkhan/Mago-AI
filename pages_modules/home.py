"""
pages_modules/home.py
=====================

Landing page: hero section, primary CTAs and a grid of feature cards.
"""

from __future__ import annotations

import streamlit as st

import config
from constants import FEATURE_CARDS
from utils import session
from utils.i18n import t
from utils.ui import bi, logo_data_uri
from utils.wellness_ui import render_motivation, render_recommendations, render_tip


def _go(page: str) -> None:
    """Navigate to another page by updating session state and rerunning."""
    st.session_state["page"] = page
    st.rerun()


def _render_wellness() -> None:
    """Render the AI wellness block: recommendations, tip, motivation."""
    patient = session.current_patient()

    # Determine the week: logged-in patient's auto-advanced week, or a selector.
    if patient:
        from utils.preg import effective_week

        week = effective_week(patient)
        render_recommendations(week, personalised=True)
    else:
        st.caption(f"🔐 {t('wellness.login_hint')}")
        week = st.slider(
            t("wellness.set_week"), min_value=1, max_value=42, value=20,
            key="home_week",
        )
        render_recommendations(week, personalised=False)

    col1, col2 = st.columns(2)
    with col1:
        render_tip(refresh_key="home")
    with col2:
        render_motivation()


def render() -> None:
    """Render the Mago-AI home page."""
    # ---- Hero ---------------------------------------------------------- #
    uri = logo_data_uri()
    logo_html = (
        f"<img src='{uri}' class='mago-hero-logo' alt='Mago-AI'/>" if uri else ""
    )
    st.markdown(
        f"""
        <div class="mago-hero">
            <div class="mago-hero-inner">
                {logo_html}
                <div class="mago-hero-copy">
                    <div class="mago-hero-badge">
                        {config.APP_NAME_BN} · {config.APP_NAME}</div>
                    <h1 class="mago-hero-title">{t('home.hero_title')}</h1>
                    <p class="mago-hero-sub">{t('home.hero_sub')}</p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns(3)
    with cta1:
        if st.button(t("home.cta_voice"), width='stretch', type="primary"):
            _go("voicecare")
    with cta2:
        if st.button(t("home.cta_doctor"), width='stretch'):
            _go("doctor")
    with cta3:
        if st.button(t("home.cta_donor"), width='stretch'):
            # Open the Blood Donor page on its "Become a donor" tab.
            st.session_state["blood_tab"] = "register"
            _go("blood")

    st.write("")

    # ---- AI wellness section ------------------------------------------- #
    _render_wellness()

    # ---- Feature grid -------------------------------------------------- #
    st.markdown(
        f"<div class='mago-section-title'>{t('home.features_title')}</div>",
        unsafe_allow_html=True,
    )

    cols = st.columns(4)
    for idx, feat in enumerate(FEATURE_CARDS):
        with cols[idx % 4]:
            st.markdown(
                f"""
                <div class="mago-feature-card">
                    <div class="mago-feature-icon">{feat['icon']}</div>
                    <div class="mago-feature-title">{bi(feat['title'])}</div>
                    <div class="mago-feature-desc">{bi(feat['desc'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                bi(feat["title"]),
                key=f"feat_{feat['page']}",
                width='stretch',
            ):
                _go(str(feat["page"]))

    # ---- Reassurance strip -------------------------------------------- #
    st.write("")
    st.markdown(
        f"""
        <div class="mago-reassure">
            🇧🇩 {t('app.tagline')} &nbsp;•&nbsp; {t('common.disclaimer_short')}
        </div>
        """,
        unsafe_allow_html=True,
    )
