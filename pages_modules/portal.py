"""
pages_modules/portal.py
=======================

Patient care portal — the personalised home for a logged-in mother.

Shows her profile, lets her log time-to-time check-ins (vitals + symptoms),
runs the risk engine on each check-in, stores the history, draws trend charts,
and — if a check-in is HIGH risk — emails her family/emergency contacts.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

import datetime as _dt

import referral_data as rd
from services import ai_service
from services import db_service as db
from services.risk_engine import RISK_META, RiskInput, RiskLevel, assess_risk
from utils import session
from utils.emergency import alert_family, nearest_facility, render_nearest_card
from utils.i18n import get_lang, t
from utils.preg import effective_week
from utils.ui import bi, page_header
from utils.wellness_ui import render_motivation, render_recommendations, render_tip


def _profile_card(patient: dict) -> None:
    """Render the patient's profile summary card."""
    contacts = db.get_contacts(patient["id"])
    fam = ", ".join(c["name"] for c in contacts) or "—"
    st.markdown(
        f"""
        <div class="mago-card mago-glass">
            <div class="mago-card-title">👩 {patient['name']}</div>
            <div class="mago-card-body">
                <span class="mago-badge" style="background:#1FB6A6;">
                    {t('portal.code')}: {patient['code']}</span>
                &nbsp;
                <span class="mago-week-pill">
                    {t('timeline.select_week')}: {patient.get('pregnancy_week', 1)}</span>
                <p style="margin-top:10px;">
                    📍 {(patient.get('upazila') + ', ') if patient.get('upazila') else ''}{patient.get('district', '—')}, {patient.get('division', '—')}
                    &nbsp;·&nbsp; 🩸 {patient.get('blood_group') or '—'}
                    &nbsp;·&nbsp; 👨‍👩‍👧 {fam}
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


_BLOOD_GROUPS = ["", "A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]
_MAX_CONTACTS = 3


def _edit_profile(patient: dict) -> None:
    """Let the patient edit their personal info and family contacts."""
    with st.expander(f"✏️ {t('portal.edit_profile')}"):
        # District + Upazila are outside the form (dependent dropdown).
        all_d = rd.all_district_names()
        cur_d = patient.get("district") if patient.get("district") in all_d else all_d[0]
        ec1, ec2 = st.columns(2)
        with ec1:
            district = st.selectbox(
                t("referral.district"), all_d, index=all_d.index(cur_d),
                format_func=lambda d: f"{d} · {rd.district_bn(d)}",
                key="edit_district",
            )
        with ec2:
            ups = rd.upazilas_for(district)
            cur_u = patient.get("upazila")
            u_index = ups.index(cur_u) if cur_u in ups else 0
            upazila = st.selectbox(
                t("reg.upazila"), ups if ups else ["—"],
                index=u_index if ups else 0,
                key=f"edit_upazila_{district}",
            )

        with st.form("edit_profile_form"):
            f1, f2 = st.columns(2)
            with f1:
                name = st.text_input(t("reg.name"), value=patient.get("name", ""))
                age = st.number_input(
                    t("reg.age"), 12, 60, int(patient.get("age") or 25)
                )
                week = st.number_input(
                    t("reg.week"), 1, 42, int(patient.get("pregnancy_week") or 1)
                )
            with f2:
                bg = patient.get("blood_group") or ""
                blood = st.selectbox(
                    t("reg.blood"), _BLOOD_GROUPS,
                    index=_BLOOD_GROUPS.index(bg) if bg in _BLOOD_GROUPS else 0,
                )
                village = st.text_input(
                    t("reg.village"), value=patient.get("place") or ""
                )
            history = st.text_area(
                t("reg.history"), value=patient.get("history") or "", height=70
            )

            # ---- Family contacts (add / edit / remove) ----------------- #
            st.markdown(f"**👨‍👩‍👧 {t('portal.family_contacts')}**")
            st.caption(t("portal.family_contacts_hint"))
            existing = db.get_contacts(patient["id"])
            contacts = []
            for i in range(_MAX_CONTACTS):
                ex = existing[i] if i < len(existing) else {}
                cc1, cc2, cc3 = st.columns([1.1, 0.9, 1.4])
                with cc1:
                    cn = st.text_input(
                        f"{t('reg.contact_name')} {i + 1}",
                        value=ex.get("name", ""), key=f"ec_name_{i}",
                    )
                with cc2:
                    crel = st.text_input(
                        f"{t('reg.relation')} {i + 1}",
                        value=ex.get("relation", ""), key=f"ec_rel_{i}",
                    )
                with cc3:
                    cem = st.text_input(
                        f"{t('reg.contact_email')} {i + 1}",
                        value=ex.get("email", ""), key=f"ec_email_{i}",
                    )
                contacts.append({"name": cn, "relation": crel, "email": cem})

            saved = st.form_submit_button(
                f"💾 {t('portal.save_changes')}",
                width='stretch', type="primary",
            )

        if saved:
            if not name.strip():
                st.error(t("common.required"))
                return
            try:
                db.update_patient(patient["id"], {
                    "name": name.strip(),
                    "age": int(age),
                    "pregnancy_week": int(week),
                    "division": rd.division_of(district) or "",
                    "district": district,
                    "upazila": upazila if upazila and upazila != "—" else None,
                    "place": village.strip() or None,
                    "blood_group": blood or None,
                    "history": history.strip() or None,
                })
                db.set_contacts(patient["id"], contacts)
                db.add_event(patient["id"], "profile", "✏️",
                             t("portal.profile_updated"))
                session.log_activity("profile", f"{name.strip()}: profile updated")
                st.success(f"✅ {t('portal.profile_updated')}")
                st.rerun()
            except Exception as exc:  # pragma: no cover
                st.error(t("common.error"))


def _progress_visual(week: int) -> None:
    """Render a pregnancy progress bar + circular indicator (week / 40)."""
    week = max(1, min(int(week), 40))
    pct = round(week / 40 * 100)
    # Trimester colour.
    color = "#FF6B81" if week <= 13 else ("#1FB6A6" if week <= 27 else "#2BB673")
    angle = pct * 3.6  # degrees for the conic gauge

    st.markdown(
        f"""
        <div class="mago-card mago-progress-card">
            <div class="mago-progress-ring"
                 style="background: conic-gradient({color} {angle}deg,
                        var(--light-gray) {angle}deg);">
                <div class="mago-progress-ring-inner">
                    <div class="mago-progress-week">{week}</div>
                    <div class="mago-progress-of">/ 40</div>
                </div>
            </div>
            <div class="mago-progress-meta">
                <div class="mago-progress-title">
                    {t('timeline.select_week')} {week} / 40</div>
                <div class="mago-progress-bar-track">
                    <div class="mago-progress-bar-fill"
                         style="width:{pct}%; background:{color};"></div>
                </div>
                <div class="mago-progress-pct">{pct}% {t('progress.complete')}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _health_timeline(patient: dict) -> None:
    """Render the patient's chronological health timeline."""
    st.markdown(
        f"<div class='mago-section-title'>{t('portal.timeline')}</div>",
        unsafe_allow_html=True,
    )
    events = db.get_events(patient["id"])
    if not events:
        st.caption(t("portal.timeline_empty"))
        return

    # Group events by calendar date for a clean "June 20 / June 21 …" look.
    # NOTE: the HTML is kept on a single line with NO leading whitespace — any
    # indentation here makes Streamlit's markdown treat it as a code block.
    rows = []
    last_date = None
    for ev in events:
        raw = str(ev.get("created_at", ""))
        date_part = raw.replace("T", " ").split(" ")[0]  # YYYY-MM-DD
        try:
            d = _dt.datetime.strptime(date_part, "%Y-%m-%d")
            nice = d.strftime("%b %d")
        except ValueError:
            nice = date_part
        show_date = nice if nice != last_date else ""
        last_date = nice
        icon = ev.get("icon") or "•"
        detail = ev.get("detail") or ""
        rows.append(
            f'<div class="mago-tl-row">'
            f'<div class="mago-tl-date">{show_date}</div>'
            f'<div class="mago-tl-dot">{icon}</div>'
            f'<div class="mago-tl-detail">{detail}</div>'
            f'</div>'
        )
    html = (
        f'<div class="mago-card mago-timeline-wrap">{"".join(rows)}</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def _maybe_alert_family(patient: dict, reason: str, action: str) -> None:
    """Email the patient's family on a high-risk event, log it, show referral."""
    f = nearest_facility(patient)
    if f:
        db.add_event(patient["id"], "referral", "🏥",
                     f"{t('timeline_ev.referred')}: {f['name']}")

    # Shared helper sends the email, logs the alert and prints the result.
    alert_family(patient, reason, action)
    render_nearest_card(patient)


def _suggest_donors(patient: dict) -> None:
    """On a high-risk event, suggest matching blood donors for the patient.

    Matches the patient's blood group + district first; if none, widens to the
    same blood group in any district. Shown so the family can arrange blood fast
    if a transfusion is needed.
    """
    blood = patient.get("blood_group")
    district = patient.get("district")
    if not blood:
        return  # no blood group on file — nothing to match

    try:
        donors = db.search_donors(blood_type=blood, district=district)
        if not donors:
            donors = db.search_donors(blood_type=blood, district=None)
    except Exception:
        return  # donors table not set up / unreachable — skip silently

    if not donors:
        return

    lang = get_lang()
    st.markdown(
        f"<div class='mago-section-title'>🩸 {t('portal.donor_suggest')} "
        f"({blood})</div>",
        unsafe_allow_html=True,
    )
    st.caption(t("portal.donor_suggest_hint"))
    for d in donors[:5]:
        dist = d.get("district") or "—"
        if lang == "bn" and d.get("district"):
            dist = rd.district_bn(d["district"])
        st.markdown(
            f"""
            <div class="mago-card mago-donor-card">
                <div class="mago-donor-row">
                    <span class="mago-donor-blood">{d['blood_type']}</span>
                    <div class="mago-donor-info">
                        <div class="mago-donor-name">🧑 {d['name']}</div>
                        <div class="mago-donor-loc">📍 {dist}</div>
                    </div>
                    <a class="mago-donor-call" href="tel:{d['phone']}">
                        {t('blood.call')}<br><b>{d['phone']}</b></a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    session.log_activity("blood", f"suggested {len(donors)} donors for {patient['name']}")


def _new_checkin(patient: dict) -> None:
    """Render the new-check-in form and process a submission."""
    with st.expander(f"➕ {t('portal.new_checkin')}", expanded=True):
        with st.form("checkin_form"):
            c1, c2 = st.columns(2)
            with c1:
                week = st.number_input(
                    t("reg.week"), 1, 42, int(patient.get("pregnancy_week", 1))
                )
                systolic = st.number_input(t("risk.bp_sys"), 70, 220, 120)
                glucose = st.number_input(
                    t("risk.glucose"), 2.0, 20.0, 4.8, step=0.1, format="%.1f"
                )
                weight_gain = st.number_input(
                    t("risk.weight_gain"), 0.0, 40.0, 8.0, step=0.5, format="%.1f"
                )
            with c2:
                diastolic = st.number_input(t("risk.bp_dia"), 40, 140, 80)
                fetal = st.number_input(t("risk.fetal"), 0, 50, 10)
                symptoms = st.text_area(t("portal.symptoms"), height=96)

            submitted = st.form_submit_button(
                t("portal.save_checkin"), width='stretch', type="primary"
            )

        if not submitted:
            return

        result = assess_risk(
            RiskInput(int(systolic), int(diastolic), float(glucose),
                      int(week), float(weight_gain), int(fetal))
        )
        reason_text = " ".join(bi(r) for r in result.reasons)

        db.add_checkin(
            patient["id"],
            {
                "pregnancy_week": int(week),
                "systolic": int(systolic),
                "diastolic": int(diastolic),
                "glucose": float(glucose),
                "weight_gain": float(weight_gain),
                "fetal_movements": int(fetal),
                "symptoms": symptoms.strip() or None,
                "risk_level": result.level.name,
                "note": reason_text[:300],
            },
        )
        # Keep the patient's current week in sync.
        db.update_patient(patient["id"], {"pregnancy_week": int(week)})
        patient["pregnancy_week"] = int(week)
        session.refresh_patient(patient)
        session.log_activity(
            "checkin", f"{patient['name']}: {result.level.name} risk"
        )

        # ---- timeline events ------------------------------------------- #
        db.add_event(
            patient["id"], "checkin", "🩺",
            f"BP {int(systolic)}/{int(diastolic)}, "
            f"{t('risk.glucose').split('(')[0].strip()} {float(glucose):.1f}",
        )
        _RISK_EV_ICON = {"LOW": "🟢", "MODERATE": "🟡", "HIGH": "🔴"}
        db.add_event(
            patient["id"], "risk", _RISK_EV_ICON.get(result.level.name, "•"),
            f"{t(RISK_META[result.level]['key'])}",
        )

        meta = RISK_META[result.level]
        st.success(t("portal.checkin_saved"))
        st.markdown(
            f"<div class='mago-risk-banner' style='background:{meta['color']}1A;"
            f"border-left:6px solid {meta['color']};'>"
            f"<div class='mago-risk-level' style='color:{meta['color']};'>"
            f"{meta['emoji']} {t(meta['key'])}</div></div>",
            unsafe_allow_html=True,
        )
        st.info(bi(result.action))

        if result.level == RiskLevel.HIGH:
            _maybe_alert_family(patient, reason_text, bi(result.action))
            _suggest_donors(patient)


def _history_and_trends(patient: dict) -> None:
    """Render the patient's check-in history table and trend charts."""
    checkins = db.get_checkins(patient["id"])
    if not checkins:
        st.caption(t("portal.no_history"))
        return

    df = pd.DataFrame(checkins)

    # ---- trends -------------------------------------------------------- #
    st.markdown(
        f"<div class='mago-section-title'>📈 {t('portal.trends')}</div>",
        unsafe_allow_html=True,
    )
    df["bp"] = df["systolic"].astype(str) + "/" + df["diastolic"].astype(str)
    df["n"] = range(1, len(df) + 1)

    tc1, tc2 = st.columns(2)
    with tc1:
        fig_bp = px.line(
            df, x="n", y=["systolic", "diastolic"], markers=True,
            labels={"n": "Check-in", "value": "BP", "variable": ""},
            color_discrete_sequence=["#FF6B81", "#1FB6A6"],
        )
        fig_bp.update_layout(height=260, margin=dict(l=10, r=10, t=30, b=10),
                             paper_bgcolor="rgba(0,0,0,0)", title="Blood pressure")
        st.plotly_chart(fig_bp, width='stretch')
    with tc2:
        fig_g = px.line(
            df, x="n", y="glucose", markers=True,
            labels={"n": "Check-in", "glucose": "mmol/L"},
            color_discrete_sequence=["#F4A93C"],
        )
        fig_g.update_layout(height=260, margin=dict(l=10, r=10, t=30, b=10),
                            paper_bgcolor="rgba(0,0,0,0)", title="Blood glucose")
        st.plotly_chart(fig_g, width='stretch')

    # ---- history table ------------------------------------------------- #
    st.markdown(
        f"<div class='mago-section-title'>🗂️ {t('portal.history')}</div>",
        unsafe_allow_html=True,
    )
    show = df[["created_at", "pregnancy_week", "bp", "glucose",
               "fetal_movements", "risk_level", "symptoms"]].copy()
    show.columns = ["Date", "Week", "BP", "Glucose", "Fetal", "Risk", "Symptoms"]
    st.dataframe(show.iloc[::-1], width='stretch', hide_index=True)


def _build_profile(patient: dict, checkins: list) -> dict:
    """Assemble the patient profile + latest data for the AI summary."""
    latest = checkins[-1] if checkins else {}
    none = t("summary.none")

    vitals = none
    symptoms = none
    risk = none
    if latest:
        vitals = (
            f"BP {latest.get('systolic')}/{latest.get('diastolic')}, "
            f"glucose {latest.get('glucose')} mmol/L, "
            f"weight gain {latest.get('weight_gain')} kg, "
            f"fetal movements {latest.get('fetal_movements')}/2h"
        )
        symptoms = latest.get("symptoms") or none
        risk = latest.get("risk_level") or none

    # Simple BP trend across the last few check-ins.
    trend = none
    if len(checkins) >= 2:
        first_sys = checkins[0].get("systolic") or 0
        last_sys = latest.get("systolic") or 0
        if last_sys > first_sys + 8:
            trend = "Blood pressure rising across recent check-ins"
        elif last_sys < first_sys - 8:
            trend = "Blood pressure falling across recent check-ins"
        else:
            trend = "Vitals broadly stable across recent check-ins"

    return {
        "name": patient.get("name"),
        "age": patient.get("age"),
        "week": patient.get("pregnancy_week"),
        "blood_group": patient.get("blood_group"),
        "district": patient.get("district"),
        "upazila": patient.get("upazila"),
        "history": patient.get("history"),
        "latest_vitals": vitals,
        "symptoms": symptoms,
        "risk_level": risk,
        "trend": trend,
    }


def _health_summary(patient: dict) -> None:
    """Render the one-click AI Health Summary (referral report) section."""
    st.markdown(
        f"<div class='mago-section-title'>{t('summary.title')}</div>",
        unsafe_allow_html=True,
    )
    st.caption(t("summary.subtitle"))

    checkins = db.get_checkins(patient["id"])
    state_key = f"summary_{patient['id']}"

    btn_label = (
        t("summary.regenerate") if state_key in st.session_state
        else t("summary.generate")
    )
    if st.button(btn_label, width='stretch', type="primary"):
        if not checkins:
            st.warning(t("summary.need_checkin"))
        else:
            profile = _build_profile(patient, checkins)
            with st.spinner(t("summary.generating")):
                report = ai_service.summarize_patient(profile, lang=get_lang())
            st.session_state[state_key] = {
                "report": report,
                "when": _dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
            session.log_activity("summary", f"{patient['name']}: report generated")

    # Render the stored report as a printable referral card.
    data = st.session_state.get(state_key)
    if data:
        loc = ", ".join(
            x for x in [patient.get("upazila"), patient.get("district")] if x
        ) or "—"
        st.markdown(
            f"""
            <div class="mago-card mago-report-card">
                <div class="mago-report-head">
                    <div>
                        <div class="mago-report-title">🧾 {t('summary.report_for')}
                            {patient.get('name')}</div>
                        <div class="mago-report-meta">
                            {t('portal.code')}: {patient.get('code')} ·
                            {t('reg.age')}: {patient.get('age')} ·
                            {t('timeline.select_week')}: {patient.get('pregnancy_week')} ·
                            📍 {loc}
                        </div>
                    </div>
                    <div class="mago-report-date">
                        {t('summary.generated_on')}<br>{data['when']}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(data["report"])
        st.caption("🖨️ " + t("summary.print_hint"))

        # Plain-text download for sharing / printing.
        txt = (
            f"{t('summary.report_for')} {patient.get('name')} "
            f"({patient.get('code')})\n"
            f"{t('summary.generated_on')}: {data['when']}\n"
            f"{'='*48}\n\n{data['report']}\n"
        )
        st.download_button(
            t("summary.download"),
            data=txt.encode("utf-8"),
            file_name=f"mago_report_{patient.get('code', 'patient')}.txt",
            mime="text/plain",
            width='stretch',
        )


def render() -> None:
    """Render the patient portal (requires login)."""
    page_header(t("portal.title"), t("portal.subtitle"))

    patient = session.current_patient()
    if patient is None:
        st.warning(t("auth.guest_note"))
        if st.button(f"🔐 {t('auth.login')} / {t('auth.register')}",
                     width='stretch', type="primary"):
            st.session_state["page"] = "account"
            st.rerun()
        return

    # Re-fetch the freshest record so history reflects new check-ins.
    fresh = db.get_patient_by_phone(patient["phone"]) or patient
    session.refresh_patient(fresh)
    patient = fresh

    # Auto-advance the pregnancy week based on time elapsed since the last
    # recorded week, so it updates by itself (week 1 → 2 → 3 …).
    checkins = db.get_checkins(patient["id"])
    cur_week = effective_week(patient, checkins)
    patient = {**patient, "pregnancy_week": cur_week}

    _profile_card(patient)
    _edit_profile(patient)
    _progress_visual(cur_week)

    # ---- AI wellness (personalised to her week) ------------------------ #
    render_recommendations(cur_week, personalised=True)
    wc1, wc2 = st.columns(2)
    with wc1:
        render_tip(refresh_key="portal")
    with wc2:
        render_motivation()

    _new_checkin(patient)
    _history_and_trends(patient)
    _health_summary(patient)
    _health_timeline(patient)
