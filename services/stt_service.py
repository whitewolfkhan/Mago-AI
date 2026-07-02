"""
services/stt_service.py
=======================

Speech-to-text for Mago VoiceCare using faster-whisper.

faster-whisper is a free, open-source reimplementation of OpenAI Whisper that
runs comfortably on CPU (the Hugging Face free tier). The model is loaded lazily
and cached so the heavy download happens only on first use.

Bangla is well supported by Whisper; we hint the language but also allow
auto-detection so English questions still transcribe correctly.

If faster-whisper is unavailable (e.g. install failed), :func:`transcribe`
returns ``None`` and the UI falls back to a text box.
"""

from __future__ import annotations

import tempfile
from functools import lru_cache
from typing import Optional

import config
from utils.i18n import LANG_BN
from utils.logger import get_logger

log = get_logger(__name__)


@lru_cache(maxsize=1)
def _load_model():
    """Load and cache the faster-whisper model.

    Returns:
        A ``WhisperModel`` instance, or ``None`` if the library is missing.
    """
    try:
        from faster_whisper import WhisperModel

        log.info("Loading faster-whisper model '%s'…", config.WHISPER_MODEL_SIZE)
        model = WhisperModel(
            config.WHISPER_MODEL_SIZE,
            device=config.WHISPER_DEVICE,
            compute_type=config.WHISPER_COMPUTE_TYPE,
        )
        log.info("faster-whisper model ready.")
        return model
    except Exception as exc:  # pragma: no cover - import/runtime guard
        log.error("Could not load faster-whisper: %s", exc)
        return None


def is_available() -> bool:
    """Return True when speech-to-text is usable."""
    return _load_model() is not None


def transcribe(audio_bytes: bytes, lang: str = LANG_BN) -> Optional[str]:
    """Transcribe recorded audio to text.

    Args:
        audio_bytes: Raw audio bytes (e.g. WAV/WebM from the mic recorder).
        lang: Active UI language; used as a transcription hint.

    Returns:
        The transcribed text, or ``None`` if transcription was not possible.
    """
    if not audio_bytes:
        return None

    model = _load_model()
    if model is None:
        return None

    # faster-whisper reads from a file path; write the bytes to a temp file.
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        is_bangla = lang == LANG_BN
        whisper_lang = "bn" if is_bangla else None  # None => auto-detect

        # A short Bangla seed pushes Whisper to write proper Bangla *script*
        # (বাংলা) instead of romanised "bho mi bho mi" output. Without this,
        # smaller models often transliterate Bangla speech into Latin letters.
        initial_prompt = (
            "এটি একজন গর্ভবতী মায়ের বাংলা ভাষায় বলা স্বাস্থ্য সম্পর্কিত প্রশ্ন।"
            if is_bangla
            else None
        )

        segments, _info = model.transcribe(
            tmp_path,
            language=whisper_lang,
            task="transcribe",
            beam_size=5,
            best_of=5,
            temperature=0.0,
            vad_filter=True,
            initial_prompt=initial_prompt,
            condition_on_previous_text=False,
        )
        text = " ".join(segment.text.strip() for segment in segments).strip()
        return text or None
    except Exception as exc:  # pragma: no cover - runtime guard
        log.error("Transcription failed: %s", exc)
        return None
