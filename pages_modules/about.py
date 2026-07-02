"""
pages_modules/about.py
======================

About page — a warm, polished introduction to Mago-AI: what it is, our mission,
what it offers, who it's for, why it matters, and a gentle medical reminder.
"""

from __future__ import annotations

import streamlit as st

import config
from utils.i18n import t
from utils.ui import bi, page_header

# Feature highlights shown in the "What Mago-AI offers" grid.
_OFFERINGS = [
    {"icon": "🎙️", "en": "Bangla voice conversation",
     "bn": "বাংলায় ভয়েস কথোপকথন"},
    {"icon": "🩺", "en": "Empathetic health assistant",
     "bn": "সহানুভূতিশীল স্বাস্থ্য সহকারী"},
    {"icon": "🚦", "en": "Maternal risk screening",
     "bn": "মাতৃস্বাস্থ্য ঝুঁকি যাচাই"},
    {"icon": "🚨", "en": "Danger-sign alerts",
     "bn": "বিপদ চিহ্ন সতর্কতা"},
    {"icon": "🏥", "en": "Nearest hospital referral",
     "bn": "নিকটস্থ হাসপাতাল রেফারেল"},
    {"icon": "📅", "en": "Week-by-week pregnancy tracking",
     "bn": "সপ্তাহভিত্তিক গর্ভাবস্থা ট্র্যাকিং"},
    {"icon": "🍎", "en": "Local nutrition guidance",
     "bn": "স্থানীয় পুষ্টি পরামর্শ"},
    {"icon": "🤱", "en": "Newborn & baby care",
     "bn": "নবজাতক ও শিশু সেবা"},
    {"icon": "🩸", "en": "Blood donor network",
     "bn": "রক্তদাতা নেটওয়ার্ক"},
    {"icon": "🧾", "en": "AI health summary for referrals",
     "bn": "রেফারেলের জন্য AI স্বাস্থ্য সারসংক্ষেপ"},
]


def render() -> None:
    """Render the polished About page."""
    page_header(t("about.title"))

    # ---- Hero intro ---------------------------------------------------- #
    st.markdown(
        f"""
        <div class="mago-about-hero">
            <div class="mago-about-logo">🤰</div>
            <div>
                <div class="mago-about-name">{config.APP_NAME_BN} · {config.APP_NAME}</div>
                <div class="mago-about-tagline">{t('app.tagline')}</div>
            </div>
        </div>
        <div class="mago-card">
            <div class="mago-card-body" style="font-size:1.02rem;">
                {t('about.intro')}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---- Mission ------------------------------------------------------- #
    st.markdown(
        f"""
        <div class="mago-card" style="border-left:5px solid #FF6B81;">
            <div class="mago-card-title">{t('about.mission_title')}</div>
            <div class="mago-card-body">{t('about.mission')}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---- What we offer (chips grid) ------------------------------------ #
    st.markdown(
        f"<div class='mago-section-title'>{t('about.offer_title')}</div>",
        unsafe_allow_html=True,
    )
    chips = "".join(
        f"<div class='mago-offer-chip'><span class='mago-offer-icon'>{o['icon']}</span>"
        f"<span>{bi(o)}</span></div>"
        for o in _OFFERINGS
    )
    st.markdown(f"<div class='mago-offer-grid'>{chips}</div>", unsafe_allow_html=True)

    # ---- Who it's for + Why it matters --------------------------------- #
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"""
            <div class="mago-card" style="border-left:5px solid #1FB6A6;">
                <div class="mago-card-title">{t('about.who_title')}</div>
                <div class="mago-card-body">{t('about.who')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="mago-card" style="border-left:5px solid #FF6B81;">
                <div class="mago-card-title">{t('about.why_title')}</div>
                <div class="mago-card-body">{t('about.why')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ---- Gentle reminder ----------------------------------------------- #
    st.markdown(
        f"""
        <div class="mago-card mago-about-note">
            <div class="mago-card-title">{t('about.note_title')}</div>
            <div class="mago-card-body">{t('about.note')}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---- Closing line -------------------------------------------------- #
    st.markdown(
        f"""
        <div class="mago-about-closing">
            🇧🇩 {t('app.tagline')}
        </div>
        """,
        unsafe_allow_html=True,
    )
