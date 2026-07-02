"""
pages_modules/doctor.py
=======================

Mago Doctor AI — an empathetic maternal & newborn health chat assistant.

Uses Streamlit's chat primitives with persistent session history. History is
shared with VoiceCare via the same session-state list so the experience feels
like one continuous companion (Mago Companion).
"""

from __future__ import annotations

import streamlit as st

from constants import DOCTOR_STARTERS
from services import ai_service
from utils import session
from utils.i18n import get_lang, t
from utils.ui import bi, page_header

# Shared chat history key (Mago Companion).
HISTORY_KEY = "chat_history"


def _ensure_history() -> list[dict]:
    """Return the shared chat history, creating it if needed."""
    if HISTORY_KEY not in st.session_state:
        st.session_state[HISTORY_KEY] = []
    return st.session_state[HISTORY_KEY]


def _answer(question: str) -> None:
    """Append the user's question and Mago's answer to the shared history."""
    history = _ensure_history()
    history.append({"role": "user", "text": question})

    # Convert stored history into the (role, text) tuples the service expects.
    prior = [(m["role"], m["text"]) for m in history[:-1]]
    with st.spinner(t("common.thinking")):
        reply = ai_service.ask_doctor(
            question, lang=get_lang(), history=prior,
            patient=session.current_patient(),
        )
    history.append({"role": "model", "text": reply})
    session.log_activity("ai", question[:60])

    # Add to the patient's health timeline (best-effort) if logged in.
    patient = session.current_patient()
    if patient:
        from services import db_service as db

        db.add_event(patient["id"], "ai", "💬",
                     f"{t('timeline_ev.asked')}: {question[:50]}")


def render() -> None:
    """Render the Mago Doctor AI chat page."""
    page_header(t("doctor.title"), t("doctor.subtitle"))

    history = _ensure_history()

    # ---- Starter chips (only before the first question) --------------- #
    if not history:
        st.markdown(
            f"<div class='mago-section-title'>{t('doctor.starter_title')}</div>",
            unsafe_allow_html=True,
        )
        cols = st.columns(2)
        for idx, starter in enumerate(DOCTOR_STARTERS):
            with cols[idx % 2]:
                if st.button(
                    bi(starter), key=f"starter_{idx}", width='stretch'
                ):
                    _answer(bi(starter))
                    st.rerun()

    # ---- Conversation -------------------------------------------------- #
    for msg in history:
        role = "user" if msg["role"] == "user" else "assistant"
        avatar = "🧑" if role == "user" else "🤰"
        with st.chat_message(role, avatar=avatar):
            st.markdown(msg["text"])

    # ---- Input --------------------------------------------------------- #
    prompt = st.chat_input(t("doctor.placeholder"))
    if prompt:
        _answer(prompt)
        st.rerun()

    if history:
        if st.button(f"🗑️ {t('common.clear')}"):
            st.session_state[HISTORY_KEY] = []
            st.rerun()
