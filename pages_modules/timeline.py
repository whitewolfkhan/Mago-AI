"""
pages_modules/timeline.py
=========================

Mago Timeline — week-by-week pregnancy tracker.

The mother picks her current week; the page shows her trimester, the baby's
development, her own changes, weekly advice and a nutrition tip, plus a small
progress bar across the 40-week journey.
"""

from __future__ import annotations

import streamlit as st

from timeline_data import get_timeline_entry
from utils.i18n import t
from utils.ui import bi, page_header

_TRIMESTER_LABEL = {
    1: {"en": "First Trimester", "bn": "প্রথম ত্রৈমাসিক"},
    2: {"en": "Second Trimester", "bn": "দ্বিতীয় ত্রৈমাসিক"},
    3: {"en": "Third Trimester", "bn": "তৃতীয় ত্রৈমাসিক"},
}


def render() -> None:
    """Render the Mago Timeline page."""
    page_header(t("timeline.title"), t("timeline.subtitle"))

    week = st.slider(t("timeline.select_week"), min_value=1, max_value=42, value=20)
    entry = get_timeline_entry(week)

    # Journey progress bar (capped at 40 weeks for display).
    st.progress(min(week, 40) / 40.0)

    trimester_label = bi(_TRIMESTER_LABEL[entry["trimester"]])
    st.markdown(
        f"""
        <div class="mago-card mago-timeline-head">
            <span class="mago-badge" style="background:#1FB6A6;">
                {t('timeline.trimester')} {entry['trimester']} · {trimester_label}
            </span>
            <span class="mago-week-pill">{t('timeline.select_week')}: {week}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cards = [
        ("👶", t("timeline.baby"), bi(entry["baby"])),
        ("🤰", t("timeline.mother"), bi(entry["mother"])),
        ("💡", t("timeline.advice"), bi(entry["advice"])),
        ("🍎", t("timeline.nutrition"), bi(entry["nutrition"])),
    ]

    cols = st.columns(2)
    for idx, (icon, title, body) in enumerate(cards):
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="mago-card mago-timeline-card">
                    <div class="mago-card-title">{icon} {title}</div>
                    <div class="mago-card-body">{body}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
