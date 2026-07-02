"""
utils/ui.py
===========

Reusable Streamlit UI building blocks shared across all Mago-AI pages.

Keeping these helpers in one place avoids duplicated HTML/markdown and gives the
whole app a consistent medical look (rounded cards, section headers, badges).
"""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path
from typing import Optional

import streamlit as st

from config import THEME
from utils.i18n import get_lang

_ROOT = Path(__file__).resolve().parent.parent


@lru_cache(maxsize=4)
def logo_data_uri(filename: str = "logo.png") -> Optional[str]:
    """Return a base64 ``data:`` URI for the logo, or ``None`` if absent.

    Looks for ``assets/<filename>``. Cached so the file is read only once.
    """
    for name in (filename, "logo.jpg", "logo.jpeg", "logo.webp"):
        path = _ROOT / "assets" / name
        if path.exists():
            mime = "image/png" if name.endswith("png") else (
                "image/webp" if name.endswith("webp") else "image/jpeg"
            )
            b64 = base64.b64encode(path.read_bytes()).decode()
            return f"data:{mime};base64,{b64}"
    return None


def has_logo() -> bool:
    """Return True when a logo image is available in assets/."""
    return logo_data_uri() is not None


def apply_theme(theme: str) -> None:
    """Set the active colour theme on the app root.

    Streamlit has no native API to toggle a custom theme attribute and it does
    NOT execute ``<script>`` tags injected via ``st.markdown``. We therefore use
    a ``components.html`` iframe whose script *does* run, reaches into the parent
    document, and sets ``data-theme`` on ``.stApp`` (which the stylesheet keys
    off). A small retry loop covers the case where the element renders slightly
    after the script runs.

    Args:
        theme: ``"light"`` or ``"dark"``.
    """
    import streamlit.components.v1 as components

    theme = "dark" if theme == "dark" else "light"
    components.html(
        f"""
        <script>
        (function() {{
            const apply = () => {{
                const doc = window.parent.document;
                const app = doc.querySelector('.stApp');
                if (app) {{
                    app.setAttribute('data-theme', '{theme}');
                    doc.documentElement.setAttribute('data-theme', '{theme}');
                    return true;
                }}
                return false;
            }};
            if (!apply()) {{
                let n = 0;
                const id = setInterval(() => {{
                    if (apply() || ++n > 20) clearInterval(id);
                }}, 50);
            }}
        }})();
        </script>
        """,
        height=0,
        width=0,
    )


def load_css(css_path: str = "assets/style.css") -> None:
    """Inject the app stylesheet once per run.

    Args:
        css_path: Path to the CSS file relative to the project root.
    """
    path = Path(__file__).resolve().parent.parent / css_path
    try:
        css = path.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        # The app must still run even if the stylesheet is missing.
        st.warning("Stylesheet not found; using default theme.")


def page_header(title: str, subtitle: str = "") -> None:
    """Render a consistent gradient page header.

    Args:
        title: The page title (may include an emoji).
        subtitle: Optional supporting line beneath the title.
    """
    sub_html = f"<p class='mago-page-sub'>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f"""
        <div class="mago-page-header">
            <h1 class="mago-page-title">{title}</h1>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def card(content_html: str, extra_class: str = "") -> None:
    """Render arbitrary HTML inside a rounded medical card."""
    st.markdown(
        f"<div class='mago-card {extra_class}'>{content_html}</div>",
        unsafe_allow_html=True,
    )


def info_card(title: str, body: str, icon: str = "", accent: str = "") -> None:
    """Render a titled information card with an optional icon and accent bar.

    Args:
        title: Card heading.
        body: Card body text (plain text or simple HTML).
        icon: Optional leading emoji/icon.
        accent: Optional CSS colour for the left accent bar.
    """
    accent_style = f"border-left: 5px solid {accent};" if accent else ""
    icon_html = f"<span class='mago-card-icon'>{icon}</span>" if icon else ""
    st.markdown(
        f"""
        <div class="mago-card" style="{accent_style}">
            <div class="mago-card-title">{icon_html}{title}</div>
            <div class="mago-card-body">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge(text: str, color: str = THEME.medical_blue) -> str:
    """Return HTML for a small coloured pill badge."""
    return (
        f"<span class='mago-badge' style='background:{color};'>{text}</span>"
    )


def bullet_list(items: list[str]) -> str:
    """Return an HTML ``<ul>`` from a list of strings."""
    lis = "".join(f"<li>{item}</li>" for item in items)
    return f"<ul class='mago-list'>{lis}</ul>"


def section_title(text: str, icon: str = "") -> None:
    """Render a small section heading with an optional icon."""
    icon_html = f"{icon} " if icon else ""
    st.markdown(
        f"<div class='mago-section-title'>{icon_html}{text}</div>",
        unsafe_allow_html=True,
    )


def bi(entry: dict, lang: Optional[str] = None) -> str:
    """Pick the language variant from a ``{en, bn}`` dict.

    Args:
        entry: A bilingual dict.
        lang: Optional explicit language; defaults to the active UI language.

    Returns:
        The chosen string (falls back to English, then the first value).
    """
    language = lang or get_lang()
    if not isinstance(entry, dict):
        return str(entry)
    return entry.get(language) or entry.get("en") or next(iter(entry.values()), "")
