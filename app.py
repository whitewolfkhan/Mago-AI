"""
app.py
======

Mago-AI (মাগো-AI) — main Streamlit entry point.

Responsibilities:
    * Configure the Streamlit page and inject the medical theme CSS.
    * Render the branded sidebar with bilingual navigation and a language switch.
    * Route to the selected feature page via the ``pages_modules`` registry.
    * Render the persistent medical-disclaimer footer.

Run locally::

    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

import config
from constants import NAV_ITEMS
from pages_modules import PAGE_RENDERERS
from utils.i18n import (
    DEFAULT_LANG,
    LANGUAGE_LABELS,
    get_lang,
    set_lang,
    t,
)
from utils import session
from utils.logger import get_logger
from utils.ui import apply_theme, load_css, logo_data_uri

log = get_logger("mago_ai.app")


# --------------------------------------------------------------------------- #
# Session bootstrap
# --------------------------------------------------------------------------- #
def _init_state() -> None:
    """Initialise required session-state keys exactly once."""
    st.session_state.setdefault("lang", DEFAULT_LANG)
    st.session_state.setdefault("page", "home")
    st.session_state.setdefault("theme", "light")


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
def _render_brand() -> None:
    """Render the sidebar brand block, using the logo image when present."""
    uri = logo_data_uri()
    if uri:
        logo_html = f"<img src='{uri}' class='mago-logo-img' alt='Mago-AI logo'/>"
    else:
        logo_html = "<div class='mago-logo'>🤰</div>"
    st.markdown(
        f"""
        <div class="mago-sidebar-brand">
            {logo_html}
            <div class="mago-logo-text">
                <span class="mago-logo-bn">{config.APP_NAME_BN}</span>
                <span class="mago-logo-en">{config.APP_NAME}</span>
            </div>
        </div>
        <div class="mago-sidebar-tagline">{t('app.tagline')}</div>
        """,
        unsafe_allow_html=True,
    )


def _render_account_box() -> None:
    """Render the login/portal account shortcut in the sidebar."""
    patient = session.current_patient()
    if patient:
        st.markdown(
            f"<div class='mago-account-box'>👩 <b>{patient['name']}</b><br>"
            f"<span class='mago-account-code'>{patient['code']}</span></div>",
            unsafe_allow_html=True,
        )
        ca, cb = st.columns(2)
        with ca:
            if st.button(f"📋 {t('nav.section')}", key="acc_portal",
                         width='stretch'):
                st.session_state["page"] = "portal"
                st.rerun()
        with cb:
            if st.button(f"🚪 {t('auth.logout')}", key="acc_logout",
                         width='stretch'):
                session.logout_patient()
                st.session_state["page"] = "home"
                st.rerun()
    else:
        if st.button(f"🔐 {t('auth.login')} / {t('auth.register')}",
                     key="acc_login", width='stretch', type="primary"):
            st.session_state["page"] = "account"
            st.rerun()


def _render_sidebar() -> None:
    """Render branding, language switch and navigation in the sidebar."""
    with st.sidebar:
        _render_brand()
        _render_account_box()

        # ---- Language switch ------------------------------------------- #
        current = get_lang()
        codes = list(LANGUAGE_LABELS.keys())
        choice = st.radio(
            t("common.language"),
            options=codes,
            index=codes.index(current),
            format_func=lambda c: LANGUAGE_LABELS[c],
            horizontal=True,
            key="lang_radio",
        )
        if choice != current:
            set_lang(choice)
            st.rerun()

        # ---- Theme switch ---------------------------------------------- #
        theme_now = st.session_state.get("theme", "light")
        theme_codes = ["light", "dark"]
        theme_labels = {
            "light": t("common.theme_light"),
            "dark": t("common.theme_dark"),
        }
        theme_choice = st.radio(
            t("common.theme"),
            options=theme_codes,
            index=theme_codes.index(theme_now),
            format_func=lambda c: theme_labels[c],
            horizontal=True,
            key="theme_radio",
        )
        if theme_choice != theme_now:
            st.session_state["theme"] = theme_choice
            st.rerun()

        st.markdown(
            f"<div class='mago-nav-label'>{t('nav.section')}</div>",
            unsafe_allow_html=True,
        )

        # ---- Navigation buttons ---------------------------------------- #
        active = st.session_state.get("page", "home")
        for item in NAV_ITEMS:
            label = f"{item['icon']}  {t(item['key'])}"
            is_active = item["id"] == active
            if st.button(
                label,
                key=f"nav_{item['id']}",
                width='stretch',
                type="primary" if is_active else "secondary",
            ):
                st.session_state["page"] = item["id"]
                st.rerun()

        st.markdown(
            f"""
            <div class="mago-sidebar-foot">
                <div>v{config.APP_VERSION}</div>
                <div>{config.TRACK}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# --------------------------------------------------------------------------- #
# Footer
# --------------------------------------------------------------------------- #
# Pages that dock a fixed chat-input bar at the bottom. The flowing footer
# would otherwise sit awkwardly above that bar, so we skip it on these pages
# (the disclaimer still lives on every other page and on the About page).
_CHAT_PAGES = {"doctor", "voicecare"}


def _render_footer() -> None:
    """Render the persistent medical-disclaimer footer (except on chat pages)."""
    if st.session_state.get("page") in _CHAT_PAGES:
        # Show only a slim disclaimer line so the docked input stays clean.
        st.markdown(
            f"<div class='mago-footer-mini'>⚕️ {t('common.disclaimer_short')} "
            f"&nbsp;·&nbsp; 🚨 {t('footer.emergency')}</div>",
            unsafe_allow_html=True,
        )
        return

    st.markdown("<div class='mago-footer-spacer'></div>", unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="mago-footer">
            <div class="mago-footer-emergency">🚨 {t('footer.emergency')}</div>
            <div class="mago-footer-disclaimer">⚕️ {t('footer.disclaimer')}</div>
            <div class="mago-footer-credit">
                {config.APP_NAME_BN} · {config.APP_NAME} — {config.HACKATHON}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------- #
# Router
# --------------------------------------------------------------------------- #
def _route() -> None:
    """Dispatch to the render function for the active page."""
    page = st.session_state.get("page", "home")
    renderer = PAGE_RENDERERS.get(page, PAGE_RENDERERS["home"])
    try:
        renderer()
    except Exception as exc:  # pragma: no cover - top-level safety net
        log.exception("Page '%s' crashed: %s", page, exc)
        st.error(f"{t('common.error')}\n\n`{exc}`")


def main() -> None:
    """Application entry point."""
    # Use the logo image as the browser-tab icon when it is available.
    from pathlib import Path

    logo_path = Path(__file__).resolve().parent / "assets" / "logo.png"
    page_icon = str(logo_path) if logo_path.exists() else config.APP_ICON

    st.set_page_config(
        page_title=f"{config.APP_NAME} · {config.APP_TAGLINE}",
        page_icon=page_icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )

    _init_state()
    load_css()
    apply_theme(st.session_state.get("theme", "light"))
    _render_sidebar()
    _route()
    _render_footer()


if __name__ == "__main__":
    main()
