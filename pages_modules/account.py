"""
pages_modules/account.py
========================

Patient account page — registration and phone + PIN login.

Public tools remain usable without an account; registering unlocks the personal
care portal (history, personalised AI, family emergency alerts).
"""

from __future__ import annotations

import streamlit as st

import referral_data as rd
from services import db_service as db
from utils import session
from utils.i18n import t
from utils.logger import get_logger
from utils.ui import page_header

log = get_logger(__name__)

_BLOOD_GROUPS = ["", "A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]


def _valid_pin(pin: str) -> bool:
    """Return True if the PIN is exactly 4 digits."""
    return pin.isdigit() and len(pin) == 4


def _render_login() -> None:
    """Render the phone + PIN login form."""
    with st.form("login_form"):
        phone = st.text_input(t("auth.phone"), key="login_phone")
        pin = st.text_input(t("auth.pin"), type="password", max_chars=4, key="login_pin")
        submitted = st.form_submit_button(
            t("auth.login_btn"), width='stretch', type="primary"
        )

    if submitted:
        patient = db.authenticate(phone.strip(), pin.strip())
        if patient:
            session.login_patient(patient)
            session.log_activity("login", f"{patient['name']} ({patient['code']})")
            st.session_state["page"] = "portal"
            st.success(f"{t('auth.welcome')}, {patient['name']}! 🎉")
            st.rerun()
        else:
            st.error(t("auth.bad_login"))


def _render_register() -> None:
    """Render the new-patient registration form.

    District and Upazila live *outside* the form so the Upazila dropdown can
    react to the chosen district (widgets inside an ``st.form`` do not rerun
    until submit, which would break the dependency).
    """
    st.markdown(f"**{t('reg.section_location')}**")
    lc1, lc2 = st.columns(2)
    with lc1:
        all_districts = rd.all_district_names()
        district = st.selectbox(
            t("referral.district"),
            all_districts,
            index=all_districts.index("Dhaka") if "Dhaka" in all_districts else 0,
            format_func=lambda d: f"{d} · {rd.district_bn(d)} ({rd.division_of(d)})",
            key="reg_district",
        )
    with lc2:
        # Upazila list depends on the selected district — updates on rerun.
        upazilas = rd.upazilas_for(district)
        upazila = st.selectbox(
            t("reg.upazila"),
            upazilas if upazilas else ["—"],
            key=f"reg_upazila_{district}",  # reset selection when district changes
        )

    village = st.text_input(
        f"📍 {t('reg.village')} ({t('common.optional')})",
        placeholder=t("referral.place_hint"),
        key="reg_village",
    )

    with st.form("register_form"):
        st.markdown(f"**{t('reg.section_personal')}**")
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input(t("reg.name"))
            phone = st.text_input(t("auth.phone"))
            age = st.number_input(t("reg.age"), min_value=12, max_value=60, value=25)
            week = st.number_input(t("reg.week"), min_value=1, max_value=42, value=1)
        with c2:
            pin = st.text_input(t("auth.pin"), type="password", max_chars=4)
            pin2 = st.text_input(t("auth.pin_confirm"), type="password", max_chars=4)
            blood = st.selectbox(t("reg.blood"), _BLOOD_GROUPS)
            history = st.text_area(
                f"{t('reg.history')} ({t('common.optional')})", height=70
            )

        st.markdown(f"**{t('reg.section_family')}**")
        st.caption(t("reg.family_hint"))
        contacts = []
        for i in range(2):
            fc1, fc2, fc3 = st.columns([1.2, 1, 1.4])
            with fc1:
                cname = st.text_input(
                    f"{t('reg.contact_name')} {i + 1}", key=f"cn_{i}"
                )
            with fc2:
                crel = st.text_input(f"{t('reg.relation')} {i + 1}", key=f"cr_{i}")
            with fc3:
                cemail = st.text_input(
                    f"{t('reg.contact_email')} {i + 1}", key=f"ce_{i}"
                )
            contacts.append(
                {"name": cname.strip(), "relation": crel.strip(),
                 "phone": "", "email": cemail.strip()}
            )

        submitted = st.form_submit_button(
            t("auth.register_btn"), width='stretch', type="primary"
        )

    if not submitted:
        return

    upazila_val = upazila if upazila and upazila != "—" else None
    place_val = village.strip() or None

    # ---- validation ---------------------------------------------------- #
    if not name.strip() or not phone.strip():
        st.error(t("common.required"))
        return
    if not _valid_pin(pin):
        st.error(t("auth.pin_format"))
        return
    if pin != pin2:
        st.error(t("auth.pin_mismatch"))
        return

    try:
        patient = db.create_patient(
            {
                "name": name.strip(),
                "phone": phone.strip(),
                "pin": pin.strip(),
                "age": int(age),
                "division": rd.division_of(district) or "",
                "district": district,
                "upazila": upazila_val,
                "place": place_val,
                "pregnancy_week": int(week),
                "blood_group": blood or None,
                "history": history.strip() or None,
            },
            [c for c in contacts if c["name"]],
        )
    except ValueError:
        st.error(t("auth.phone_taken"))
        return
    except Exception as exc:  # pragma: no cover
        log.error("Registration failed: %s", exc)
        st.error(t("common.error"))
        return

    session.login_patient(patient)
    session.log_activity("register", f"{patient['name']} ({patient['code']})")
    db.add_event(patient["id"], "register", "✅", t("timeline_ev.registered"))
    st.success(f"{t('auth.registered')}: **{patient['code']}** 🎉")
    st.session_state["page"] = "portal"
    st.rerun()


def _render_forgot_pin() -> None:
    """Render the 'Forgot PIN' recovery flow.

    Step 1 — verify identity with phone + name + district.
    Step 2 — once verified, set a new 4-digit PIN and log in.
    """
    st.caption(t("auth.forgot_hint"))

    verified_id = st.session_state.get("forgot_verified_id")

    # ---- Step 2: set a new PIN (after identity is verified) ------------ #
    if verified_id:
        st.success(f"✅ {t('auth.forgot_verified')}")
        with st.form("reset_pin_form"):
            new_pin = st.text_input(
                t("auth.new_pin"), type="password", max_chars=4, key="reset_pin1"
            )
            new_pin2 = st.text_input(
                t("auth.new_pin_confirm"), type="password", max_chars=4,
                key="reset_pin2",
            )
            done = st.form_submit_button(
                t("auth.set_pin_btn"), width='stretch', type="primary"
            )
        if done:
            if not _valid_pin(new_pin):
                st.error(t("auth.pin_format"))
                return
            if new_pin != new_pin2:
                st.error(t("auth.pin_mismatch"))
                return
            try:
                db.reset_pin(verified_id, new_pin.strip())
                patient = db.get_patient_by_phone(
                    st.session_state.get("forgot_phone", "")
                )
                st.session_state.pop("forgot_verified_id", None)
                st.session_state.pop("forgot_phone", None)
                if patient:
                    session.login_patient(patient)
                    session.log_activity("pin_reset", f"{patient['name']}")
                    st.success(f"✅ {t('auth.pin_reset_ok')}")
                    st.session_state["page"] = "portal"
                    st.rerun()
            except Exception:  # pragma: no cover
                st.error(t("common.error"))
        if st.button(t("common.clear"), key="forgot_cancel"):
            st.session_state.pop("forgot_verified_id", None)
            st.session_state.pop("forgot_phone", None)
            st.rerun()
        return

    # ---- Step 1: verify identity --------------------------------------- #
    with st.form("forgot_verify_form"):
        phone = st.text_input(t("auth.phone"), key="forgot_phone_in")
        name = st.text_input(t("reg.name"), key="forgot_name_in")
        districts = rd.all_district_names()
        district = st.selectbox(
            t("referral.district"), districts,
            index=districts.index("Dhaka") if "Dhaka" in districts else 0,
            format_func=lambda d: f"{d} · {rd.district_bn(d)}",
            key="forgot_district_in",
        )
        verify = st.form_submit_button(
            t("auth.verify_btn"), width='stretch', type="primary"
        )

    if verify:
        if not phone.strip() or not name.strip():
            st.error(t("common.required"))
            return
        patient = db.verify_identity(phone.strip(), name.strip(), district)
        if patient:
            st.session_state["forgot_verified_id"] = patient["id"]
            st.session_state["forgot_phone"] = phone.strip()
            st.rerun()
        else:
            st.error(t("auth.forgot_no_match"))


def render() -> None:
    """Render the account page (login / register tabs)."""
    page_header(t("auth.account"))

    # Already logged in -> send to portal.
    if session.is_logged_in():
        st.session_state["page"] = "portal"
        st.rerun()
        return

    st.info(t("auth.guest_note"))

    login_tab, register_tab, forgot_tab = st.tabs(
        [t("auth.login_title"), t("auth.register_title"), t("auth.forgot_title")]
    )
    with login_tab:
        _render_login()
    with register_tab:
        _render_register()
    with forgot_tab:
        _render_forgot_pin()
