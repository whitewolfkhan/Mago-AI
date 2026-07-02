"""
pages_modules/referral.py
=========================

Mago Referral — emergency referral directory (all 64 districts).

The mother selects her division and district to see **every** facility in that
district (medical-college / district hospital + upazila health complexes). She
can optionally type her place/area to highlight the nearest facility. National
emergency numbers are always shown.
"""

from __future__ import annotations

import streamlit as st

import referral_data as rd
from constants import NATIONAL_EMERGENCY
from utils.i18n import get_lang, t
from utils.ui import page_header


def _facility_card(f: dict, lang: str, highlight: bool = False) -> None:
    """Render one facility as a card."""
    name = f["name_bn"] if lang == "bn" else f["name"]
    upazila = f["upazila_bn"] if lang == "bn" else f["upazila"]
    accent = "#FF6B81" if highlight else "#1FB6A6"
    tag = "⭐ " if highlight else "🏥 "
    st.markdown(
        f"""
        <div class="mago-card mago-referral-card" style="border-left:5px solid {accent};">
            <div class="mago-referral-row">
                <span class="mago-referral-label">{tag}{f['type']}</span>
                <span class="mago-referral-value">{name}</span>
            </div>
            <div class="mago-referral-row">
                <span class="mago-referral-label">📍 {t('referral.upazila')}</span>
                <span class="mago-referral-value">{upazila}</span>
            </div>
            <div class="mago-referral-row">
                <span class="mago-referral-label">☎️ {t('referral.phone')}</span>
                <span class="mago-referral-value">
                    <a href="tel:{f['phone']}">{f['phone']}</a>
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render() -> None:
    """Render the Mago Referral directory page."""
    page_header(t("referral.title"), t("referral.subtitle"))

    lang = get_lang()

    # National emergency numbers — always visible at the top.
    st.markdown(
        f"""
        <div class="mago-card mago-emergency-strip">
            ☎️ <b>{t('referral.national')}</b> —
            🚑 {NATIONAL_EMERGENCY['ambulance']} &nbsp;|&nbsp;
            🩺 {NATIONAL_EMERGENCY['health_line']}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # If we arrived from a logged-in patient / high-risk flow, preselect.
    pre_division = st.session_state.get("ref_division")
    pre_district = st.session_state.get("ref_district")

    c1, c2 = st.columns(2)
    with c1:
        div_index = rd.DIVISIONS.index(pre_division) if pre_division in rd.DIVISIONS else 0
        division = st.selectbox(
            t("referral.division"), rd.DIVISIONS, index=div_index,
            format_func=lambda d: f"{d} · {rd.DIVISION_BN[d]}",
        )
    with c2:
        district_names = rd.district_names_for(division)
        dist_index = (
            district_names.index(pre_district)
            if pre_district in district_names else 0
        )
        district = st.selectbox(
            t("referral.district"), district_names, index=dist_index,
            format_func=lambda d: f"{d} · {rd.district_bn(d)}",
        )

    place = st.text_input(
        f"📍 {t('referral.place')} ({t('common.optional')})",
        placeholder=t("referral.place_hint"),
    )

    facilities = rd.hospitals_for(district)
    nearest = rd.suggest_nearest(district, place) if place.strip() else None

    # Highlight the suggested nearest facility first.
    if nearest:
        st.markdown(
            f"<div class='mago-section-title'>⭐ {t('referral.nearest')}</div>",
            unsafe_allow_html=True,
        )
        _facility_card(nearest, lang, highlight=True)

    st.markdown(
        f"<div class='mago-section-title'>🏥 {t('referral.all_in')} "
        f"{district if lang=='en' else rd.district_bn(district)} "
        f"({len(facilities)})</div>",
        unsafe_allow_html=True,
    )
    for f in facilities:
        is_near = nearest is not None and f["name"] == nearest["name"]
        _facility_card(f, lang, highlight=is_near)

    # Clear any one-shot preselect flags.
    st.session_state.pop("ref_division", None)
    st.session_state.pop("ref_district", None)
