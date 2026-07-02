"""
pages_modules/voicecare.py
==========================

Mago VoiceCare — Bangla voice-to-voice assistant.

Pipeline::

    🎤 record  →  Whisper STT  →  Gemini AI  →  gTTS  →  🔊 autoplay

The page degrades gracefully:
    * If the mic recorder component is missing, a text box stands in.
    * If Whisper is unavailable, the typed/uploaded text path still works.
    * If gTTS fails, the text answer is still shown.
"""

from __future__ import annotations

import base64

import streamlit as st

from services import ai_service, stt_service, tts_service
from utils import session
from utils.i18n import LANG_BN, get_lang, t
from utils.ui import page_header

VOICE_HISTORY_KEY = "voice_history"


def _ensure_history() -> list[dict]:
    """Return the VoiceCare conversation history, creating it if needed."""
    if VOICE_HISTORY_KEY not in st.session_state:
        st.session_state[VOICE_HISTORY_KEY] = []
    return st.session_state[VOICE_HISTORY_KEY]


def _autoplay_audio(audio_bytes: bytes) -> None:
    """Render an autoplaying audio element from MP3 bytes.

    ``st.audio`` does not autoplay, so we embed a small HTML5 audio tag with the
    ``autoplay`` attribute and a base64 data URI.
    """
    b64 = base64.b64encode(audio_bytes).decode()
    st.markdown(
        f"""
        <audio autoplay controls style="width:100%; margin-top:8px;">
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
        </audio>
        """,
        unsafe_allow_html=True,
    )


def _process(question: str) -> None:
    """Run AI + TTS for a transcribed/typed question and store the turn."""
    history = _ensure_history()
    lang = get_lang()

    with st.spinner(t("common.thinking")):
        prior = [(m["role"], m["text"]) for m in history]
        answer = ai_service.ask_doctor(
            question, lang=lang, history=prior, patient=session.current_patient()
        )

    # Speak in whatever language the answer actually came back in (the AI now
    # replies in Bangla for Bangla/Banglish input and English for English).
    answer_lang = ai_service.detect_language(answer)

    audio = None
    with st.spinner(t("common.speaking")):
        audio = tts_service.synthesize(
            answer, lang="bn" if answer_lang == LANG_BN else "en"
        )

    history.append({"role": "user", "text": question})
    history.append({"role": "model", "text": answer, "audio": audio})
    session.log_activity("voice", question[:60])


def _get_recorder():
    """Return the streamlit-mic-recorder callable, or ``None`` if unavailable."""
    try:
        from streamlit_mic_recorder import mic_recorder

        return mic_recorder
    except Exception:
        return None


def render() -> None:
    """Render the Mago VoiceCare page."""
    page_header(t("voice.title"), t("voice.subtitle"))

    st.info(t("voice.record_hint"))

    lang = get_lang()
    recorder = _get_recorder()
    question: str | None = None

    # ---- Audio capture ------------------------------------------------- #
    if recorder is not None:
        audio = recorder(
            start_prompt=t("voice.start"),
            stop_prompt=t("voice.stop"),
            just_once=True,
            use_container_width=True,  # mic_recorder's own param (not st.*)
            format="wav",
            key="mago_recorder",
        )
        if audio and audio.get("bytes"):
            if stt_service.is_available():
                with st.spinner(t("common.listening")):
                    text = stt_service.transcribe(audio["bytes"], lang=lang)
                if text:
                    question = text
                else:
                    st.warning(t("common.error"))
            else:
                # Mic worked, but speech-to-text (faster-whisper) isn't available.
                st.warning(t("voice.no_stt"))
    else:
        st.warning(t("voice.no_mic"))

    # ---- Text fallback ------------------------------------------------- #
    with st.form("voice_text_form", clear_on_submit=True):
        typed = st.text_input(t("voice.fallback_input"), key="voice_text")
        submitted = st.form_submit_button(t("common.send"), width='stretch')
        if submitted and typed.strip():
            question = typed.strip()

    # ---- Process a new question --------------------------------------- #
    if question:
        st.markdown(f"**{t('voice.transcription')}:** {question}")
        _process(question)

    # ---- Conversation history ----------------------------------------- #
    history = _ensure_history()
    if not history:
        st.caption(t("voice.no_audio"))

    # Show newest exchange first for a natural voice-assistant feel.
    for i in range(len(history) - 1, -1, -1):
        msg = history[i]
        if msg["role"] == "user":
            with st.chat_message("user", avatar="🧑"):
                st.markdown(msg["text"])
        else:
            with st.chat_message("assistant", avatar="🤰"):
                st.markdown(msg["text"])
                audio = msg.get("audio")
                if audio:
                    # Autoplay only the most recent answer; others get controls.
                    if i == len(history) - 1:
                        _autoplay_audio(audio)
                    else:
                        st.audio(audio, format="audio/mp3")

    if history:
        if st.button(f"🗑️ {t('common.clear')}", key="voice_clear"):
            st.session_state[VOICE_HISTORY_KEY] = []
            st.rerun()
