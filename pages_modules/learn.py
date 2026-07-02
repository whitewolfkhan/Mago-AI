"""
pages_modules/learn.py
======================

Mago Learn — a small healthcare library.

Knowledge is grouped by category (pregnancy, nutrition, delivery, breastfeeding,
newborn care, family planning) and shown as expandable Q&A cards. An optional
search box filters articles by keyword in either language.
"""

from __future__ import annotations

import streamlit as st

from constants import LEARN_LIBRARY
from glossary_data import GLOSSARY
from utils.i18n import t
from utils.ui import bi, page_header


def _matches(query: str, *texts: str) -> bool:
    """Return True if the query appears in any of the given texts."""
    q = query.strip().lower()
    if not q:
        return True
    return any(q in (text or "").lower() for text in texts)


def render() -> None:
    """Render the Mago Learn library page."""
    page_header(t("learn.title"), t("learn.subtitle"))

    query = st.text_input("🔎", placeholder=t("learn.subtitle"), label_visibility="collapsed")

    for group in LEARN_LIBRARY:
        # Filter the group's articles by the query.
        visible = [
            art
            for art in group["articles"]
            if _matches(query, bi(art["q"]), bi(art["a"]), bi(group["category"]))
        ]
        if not visible:
            continue

        st.markdown(
            f"<div class='mago-section-title'>{group['icon']} {bi(group['category'])}</div>",
            unsafe_allow_html=True,
        )
        for art in visible:
            with st.expander(bi(art["q"])):
                st.markdown(bi(art["a"]))

    # ---- Medical terms glossary --------------------------------------- #
    glossary = [
        g for g in GLOSSARY
        if _matches(query, bi(g["term"]), bi(g["meaning"]))
    ]
    if glossary:
        st.markdown(
            f"<div class='mago-section-title'>📔 {t('learn.glossary')}</div>",
            unsafe_allow_html=True,
        )
        st.caption(t("learn.glossary_hint"))
        for g in glossary:
            st.markdown(
                f"""
                <div class="mago-card mago-term-card">
                    <div class="mago-term-head">
                        <span class="mago-term-icon">{g['icon']}</span>
                        <span class="mago-term-word">{bi(g['term'])}</span>
                    </div>
                    <div class="mago-term-arrow">↓</div>
                    <div class="mago-term-meaning">{bi(g['meaning'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
