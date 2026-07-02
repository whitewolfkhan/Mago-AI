"""
services/tts_service.py
=======================

Text-to-speech for Mago VoiceCare using gTTS (Google Text-to-Speech).

gTTS supports Bengali (``bn``) out of the box and is fully free. Audio is
synthesised in-memory and returned as MP3 bytes so the caller can hand it
straight to ``st.audio`` for automatic playback.
"""

from __future__ import annotations

import io
from typing import Optional

from utils.logger import get_logger

log = get_logger(__name__)


def synthesize(text: str, lang: str = "bn") -> Optional[bytes]:
    """Convert text to speech and return MP3 bytes.

    Args:
        text: The text to speak.
        lang: gTTS language code (``"bn"`` for Bangla, ``"en"`` for English).

    Returns:
        MP3 audio bytes, or ``None`` if synthesis failed or text was empty.
    """
    text = (text or "").strip()
    if not text:
        return None

    # gTTS has a practical per-request length limit; trim very long answers.
    if len(text) > 1500:
        text = text[:1500]

    try:
        from gtts import gTTS

        buffer = io.BytesIO()
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.write_to_fp(buffer)
        buffer.seek(0)
        return buffer.read()
    except Exception as exc:  # pragma: no cover - network/runtime guard
        log.error("gTTS synthesis failed: %s", exc)
        return None
