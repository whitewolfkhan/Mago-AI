"""
pages_modules/babycare.py
=========================

Mago BabyCare — newborn care assistant.

Presents trusted newborn-care topics (breastfeeding, bathing, cord care, sleep,
vaccination, fever) as expandable bilingual cards.
"""

from __future__ import annotations

import streamlit as st

from constants import BABYCARE_TOPICS
from utils.i18n import t
from utils.ui import bi, page_header


def render() -> None:
    """Render the Mago BabyCare page."""
    page_header(t("baby.title"), t("baby.subtitle"))

    cols = st.columns(2)
    for idx, topic in enumerate(BABYCARE_TOPICS):
        with cols[idx % 2]:
            with st.expander(f"{topic['icon']}  {bi(topic['title'])}", expanded=idx < 2):
                st.markdown(bi(topic["body"]))
