"""
pages_modules/blood.py
======================

Mago Blood Donor — open donor registry + search.

Two tabs:
    * **Find a donor** — filter by blood type and district, see matching donors,
      tap to call.
    * **Become a donor** — anyone can register with name, blood type, phone and
      district.

Donor data lives in the ``donors`` table (Supabase, with SQLite fallback).
"""

from __future__ import annotations

import streamlit as st

import referral_data as rd
from services import db_service as db
from utils import session
from utils.i18n import get_lang, t
from utils.logger import get_logger
from utils.ui import page_header

log = get_logger(__name__)

_BLOOD_TYPES = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]


def _table_missing(exc: Exception) -> bool:
    """Return True when the error means the donors table isn't created yet."""
    msg = str(exc)
    return "donors" in msg and ("PGRST205" in msg or "Could not find the table" in msg)


def _donor_card(donor: dict, lang: str) -> None:
    """Render a single donor as a card with a click-to-call button."""
    district = donor.get("district") or "—"
    if lang == "bn" and donor.get("district"):
        district = rd.district_bn(donor["district"])
    st.markdown(
        f"""
        <div class="mago-card mago-donor-card">
            <div class="mago-donor-row">
                <span class="mago-donor-blood">{donor['blood_type']}</span>
                <div class="mago-donor-info">
                    <div class="mago-donor-name">🧑 {donor['name']}</div>
                    <div class="mago-donor-loc">📍 {district}</div>
                </div>
                <a class="mago-donor-call" href="tel:{donor['phone']}">
                    {t('blood.call')}<br><b>{donor['phone']}</b>
                </a>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_search() -> None:
    """Render the donor search tab."""
    lang = get_lang()
    districts = ["—"] + rd.all_district_names()
    types = ["—"] + _BLOOD_TYPES

    c1, c2 = st.columns(2)
    with c1:
        btype = st.selectbox(
            t("blood.search_type"), types,
            format_func=lambda x: t("blood.any") if x == "—" else x,
        )
    with c2:
        dist = st.selectbox(
            t("blood.search_district"), districts,
            format_func=lambda x: (
                t("blood.any") if x == "—"
                else (f"{x} · {rd.district_bn(x)}")
            ),
        )

    if st.button(t("blood.search_btn"), width='stretch', type="primary"):
        st.session_state["blood_search"] = True

    if not st.session_state.get("blood_search"):
        return

    try:
        donors = db.search_donors(
            blood_type=None if btype == "—" else btype,
            district=None if dist == "—" else dist,
        )
    except Exception as exc:  # pragma: no cover
        if _table_missing(exc):
            st.warning(t("blood.setup_needed"))
        else:
            log.error("Donor search failed: %s", exc)
            st.error(t("common.error"))
        return
    session.log_activity(
        "blood", f"search {btype if btype!='—' else 'any'} / "
        f"{dist if dist!='—' else 'any'} -> {len(donors)}"
    )

    st.markdown(
        f"<div class='mago-section-title'>🩸 {t('blood.results')} ({len(donors)})</div>",
        unsafe_allow_html=True,
    )
    if not donors:
        st.info(t("blood.none_found"))
        return

    for d in donors:
        _donor_card(d, lang)
    st.caption("ℹ️ " + t("blood.disclaimer"))


def _render_register() -> None:
    """Render the donor registration tab."""
    st.caption(t("blood.consent"))
    with st.form("donor_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input(t("blood.name"))
            phone = st.text_input(t("blood.phone"))
        with c2:
            btype = st.selectbox(t("blood.type"), _BLOOD_TYPES)
            districts = rd.all_district_names()
            dist = st.selectbox(
                t("blood.district"), districts,
                index=districts.index("Dhaka") if "Dhaka" in districts else 0,
                format_func=lambda x: f"{x} · {rd.district_bn(x)}",
            )
        submitted = st.form_submit_button(
            t("blood.register_btn"), width='stretch', type="primary"
        )

    if submitted:
        if not name.strip() or not phone.strip():
            st.error(t("common.required"))
            return
        try:
            db.add_donor(name.strip(), btype, phone.strip(), dist)
            session.log_activity("blood", f"new donor {btype} ({dist})")
            st.success(t("blood.registered"))
            st.balloons()
        except Exception as exc:
            if _table_missing(exc):
                st.warning(t("blood.setup_needed"))
            else:
                log.error("Donor registration failed: %s", exc)
                st.error(t("common.error"))


def render() -> None:
    """Render the Mago Blood Donor page."""
    page_header(t("blood.title"), t("blood.subtitle"))

    # If the user arrived via the home "Become a Donor" button, open the
    # registration tab first (st.tabs defaults to whichever tab is listed first).
    want_register = st.session_state.pop("blood_tab", None) == "register"

    if want_register:
        register_tab, search_tab = st.tabs(
            [t("blood.tab_register"), t("blood.tab_search")]
        )
    else:
        search_tab, register_tab = st.tabs(
            [t("blood.tab_search"), t("blood.tab_register")]
        )

    with register_tab:
        _render_register()
    with search_tab:
        _render_search()
