"""
pages_modules/nutrition.py
==========================

Mago Nutrition — localized maternal nutrition guidance for Bangladesh.

Renders one card per nutrient group (iron, protein, calcium, water) plus a
"foods to avoid" card, each with a bilingual bullet list.
"""

from __future__ import annotations

import streamlit as st

from constants import NUTRITION_GUIDE
from utils.i18n import get_lang, t
from utils.ui import bi, bullet_list, page_header


def render() -> None:
    """Render the Mago Nutrition page."""
    page_header(t("nutrition.title"), t("nutrition.subtitle"))

    lang = get_lang()
    # Order so "avoid" lands last.
    order = ["iron", "protein", "calcium", "water", "avoid"]

    cols = st.columns(2)
    for idx, key in enumerate(order):
        group = NUTRITION_GUIDE[key]
        items = group["items"].get(lang) or group["items"]["en"]
        accent = "#E94F4F" if key == "avoid" else "#1FB6A6"
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="mago-card" style="border-left:5px solid {accent};">
                    <div class="mago-card-title">{group['icon']} {bi(group['title'])}</div>
                    <div class="mago-card-body">{bullet_list(items)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
