"""
config.py
=========

Central configuration for Mago-AI (মাগো-AI).

Holds application-wide settings, theme constants, model configuration and
secret/key resolution. Secrets are resolved in the following priority order:

1. ``st.secrets``      (Hugging Face Spaces / Streamlit Cloud)
2. Environment variable (``.env`` via python-dotenv or the real environment)

Nothing in this module performs network access; it only *describes* the app.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Final

try:
    # python-dotenv is optional at runtime (e.g. on HF Spaces secrets are
    # injected directly), so we guard the import.
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # pragma: no cover - dotenv is a soft dependency
    pass


# --------------------------------------------------------------------------- #
# Application metadata
# --------------------------------------------------------------------------- #
APP_NAME: Final[str] = "Mago-AI"
APP_NAME_BN: Final[str] = "মাগো-AI"
APP_TAGLINE: Final[str] = "Smart Care for Moms, Better Tomorrows"
APP_TAGLINE_BN: Final[str] = "মায়ের জন্য স্মার্ট সেবা, সুন্দর আগামী"
APP_VERSION: Final[str] = "1.0.0"
APP_ICON: Final[str] = "🤰"

HACKATHON: Final[str] = "SciBlitz AI Challenge 2026 (Bangladesh)"
TRACK: Final[str] = "Track A: Health & Society"

# --------------------------------------------------------------------------- #
# AI / model configuration
# --------------------------------------------------------------------------- #
GEMINI_MODEL: Final[str] = "gemini-2.5-flash"
GEMINI_MODEL_FALLBACK: Final[str] = "gemini-1.5-flash"
GEMINI_TEMPERATURE: Final[float] = 0.6
# gemini-2.5-flash is a "thinking" model: it spends output tokens on internal
# reasoning before the visible reply. A low cap (e.g. 1024) can be fully
# consumed by thinking, truncating the answer mid-sentence. We give a generous
# budget so the user always sees a complete response.
GEMINI_MAX_TOKENS: Final[int] = 2048

# Whisper (faster-whisper) configuration.
# "small" gives noticeably better Bangla accuracy than "base" while still
# running on the free CPU tier. Override with the WHISPER_MODEL_SIZE env var
# (e.g. "medium" for best Bangla quality, "base" for fastest cold-start).
WHISPER_MODEL_SIZE: Final[str] = os.getenv("WHISPER_MODEL_SIZE", "small")
WHISPER_COMPUTE_TYPE: Final[str] = "int8"
WHISPER_DEVICE: Final[str] = "cpu"

# gTTS language codes
TTS_LANG_BN: Final[str] = "bn"
TTS_LANG_EN: Final[str] = "en"


# --------------------------------------------------------------------------- #
# Theme — soft coral, medical blue, white, light gray
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Theme:
    """Immutable colour + typography palette for the medical UI."""

    coral: str = "#FF6B81"
    coral_dark: str = "#E55369"
    coral_soft: str = "#FFE3E8"
    medical_blue: str = "#1FB6A6"        # teal-blue accent from the logo
    medical_blue_dark: str = "#159384"
    medical_blue_soft: str = "#E2F6F3"
    white: str = "#FFFFFF"
    light_gray: str = "#F5F7FA"
    gray: str = "#8A94A6"
    dark: str = "#2D3142"
    success: str = "#2BB673"
    warning: str = "#F4A93C"
    danger: str = "#E94F4F"
    font_family: str = "'Segoe UI', 'Noto Sans Bengali', system-ui, sans-serif"

    gradient_primary: str = field(
        default="linear-gradient(135deg, #FF6B81 0%, #1FB6A6 100%)"
    )


THEME: Final[Theme] = Theme()


# --------------------------------------------------------------------------- #
# Secret resolution
# --------------------------------------------------------------------------- #
def get_secret(*names: str, default: str | None = None) -> str | None:
    """Resolve a secret from ``st.secrets`` first, then the environment.

    Tries each name in order and returns the first non-empty value found.

    Args:
        *names: One or more secret names to try (e.g. ``"SUPABASE_KEY"``).
        default: Value returned when none of the names are set.

    Returns:
        The resolved secret string, or ``default``.
    """
    # st.secrets must be accessed lazily; outside a Streamlit runtime it raises.
    try:
        import streamlit as st

        for name in names:
            if name in st.secrets:
                value = str(st.secrets[name]).strip()
                if value:
                    return value
    except Exception:
        # Not running inside Streamlit, or secrets.toml absent — fall through.
        pass

    for name in names:
        value = os.getenv(name)
        if value and value.strip():
            return value.strip()
    return default


def get_api_key() -> str | None:
    """Resolve the Google Gemini API key from st.secrets or the environment."""
    return get_secret("GEMINI_API_KEY", "GOOGLE_API_KEY")


def has_api_key() -> bool:
    """Return True when a usable Gemini API key is configured."""
    return bool(get_api_key())


# ---- Supabase ------------------------------------------------------------- #
def get_supabase_url() -> str | None:
    """Return the Supabase project URL (origin only, REST path stripped)."""
    url = get_secret("SUPABASE_URL")
    if not url:
        return None
    # Accept either the bare origin or the ".../rest/v1/" REST endpoint.
    return url.split("/rest/")[0].rstrip("/")


def get_supabase_key() -> str | None:
    """Return the Supabase API key."""
    return get_secret("SUPABASE_KEY", "SUPABASE_SERVICE_KEY", "SUPABASE_ANON_KEY")


def has_supabase() -> bool:
    """Return True when Supabase credentials are configured."""
    return bool(get_supabase_url() and get_supabase_key())


# ---- Admin ---------------------------------------------------------------- #
def get_admin_password() -> str:
    """Return the admin dashboard password (default for local demos)."""
    return get_secret("ADMIN_PASSWORD", default="mago-admin-2026") or "mago-admin-2026"


# ---- Email (family emergency alerts) -------------------------------------- #
def get_email_user() -> str | None:
    """Return the SMTP/Gmail username, if configured."""
    return get_secret("EMAIL_USER", "SMTP_USER")


def get_email_pass() -> str | None:
    """Return the SMTP/Gmail app password, if configured."""
    return get_secret("EMAIL_PASS", "SMTP_PASS")


def get_email_from_name() -> str:
    """Return the friendly From-name for emergency emails."""
    return get_secret("EMAIL_FROM_NAME", default="Mago-AI Emergency Alert") or "Mago-AI Emergency Alert"


def has_email() -> bool:
    """Return True when real email sending is configured."""
    return bool(get_email_user() and get_email_pass())


# SMTP defaults (Gmail). Override via env if using another provider.
SMTP_HOST: Final[str] = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT: Final[int] = int(os.getenv("SMTP_PORT", "587"))
