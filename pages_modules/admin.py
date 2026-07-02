"""
pages_modules/admin.py
======================

Admin dashboard — password-gated.

Provides:
    * KPI cards (patients, check-ins, alerts, high-risk count)
    * Analytics charts (risk distribution, patients by division, week histogram)
    * Patients table and alerts table
    * Live activity monitor for the current running session
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

import config
from services import db_service as db
from utils import session
from utils.i18n import t
from utils.ui import page_header

_KIND_ICON = {
    "login": "🔑", "register": "🆕", "checkin": "🩺", "ai": "💬",
    "voice": "🎙️", "alert": "🚨", "risk": "🚦",
}


def _password_gate() -> bool:
    """Render the admin password prompt. Returns True once unlocked."""
    if session.admin_unlocked():
        return True

    st.markdown(f"### 🔒 {t('admin.locked')}")
    with st.form("admin_gate"):
        pw = st.text_input(t("admin.password"), type="password")
        ok = st.form_submit_button(t("admin.enter"), type="primary")
    if ok:
        if pw == config.get_admin_password():
            session.unlock_admin()
            st.rerun()
        else:
            st.error(t("admin.wrong_pw"))
    return False


def _kpis(patients, checkins_count, alerts, high_risk) -> None:
    """Render the KPI metric cards."""
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric(t("admin.kpi_patients"), len(patients))
    c2.metric(t("admin.kpi_checkins"), checkins_count)
    c3.metric(t("admin.kpi_alerts"), len(alerts))
    c4.metric(t("admin.kpi_highrisk"), high_risk)
    c5.metric(t("blood.total"), db.count_donors())


def _analytics(patients, all_checkins) -> None:
    """Render analytics charts from patient + check-in data."""
    st.markdown(
        f"<div class='mago-section-title'>📊 {t('admin.analytics')}</div>",
        unsafe_allow_html=True,
    )
    col1, col2, col3 = st.columns(3)

    # Risk distribution (from check-ins).
    with col1:
        if all_checkins:
            df = pd.DataFrame(all_checkins)
            counts = df["risk_level"].fillna("LOW").value_counts().reset_index()
            counts.columns = ["risk", "count"]
            fig = px.pie(
                counts, names="risk", values="count", hole=0.55,
                color="risk",
                color_discrete_map={"LOW": "#2BB673", "MODERATE": "#F4A93C",
                                    "HIGH": "#E94F4F"},
                title=t("admin.risk_dist"),
            )
            fig.update_layout(height=280, margin=dict(l=10, r=10, t=40, b=10),
                              paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, width='stretch')
        else:
            st.caption(t("admin.no_data"))

    # Patients by division.
    with col2:
        if patients:
            dfp = pd.DataFrame(patients)
            by_div = dfp["division"].fillna("—").value_counts().reset_index()
            by_div.columns = ["division", "count"]
            fig = px.bar(
                by_div, x="division", y="count",
                color_discrete_sequence=["#1FB6A6"], title=t("admin.by_division"),
            )
            fig.update_layout(height=280, margin=dict(l=10, r=10, t=40, b=10),
                              paper_bgcolor="rgba(0,0,0,0)", xaxis_title="",
                              yaxis_title="")
            st.plotly_chart(fig, width='stretch')
        else:
            st.caption(t("admin.no_data"))

    # Pregnancy week histogram.
    with col3:
        if patients:
            dfp = pd.DataFrame(patients)
            fig = px.histogram(
                dfp, x="pregnancy_week", nbins=14,
                color_discrete_sequence=["#FF6B81"], title=t("admin.by_week"),
            )
            fig.update_layout(height=280, margin=dict(l=10, r=10, t=40, b=10),
                              paper_bgcolor="rgba(0,0,0,0)", xaxis_title="",
                              yaxis_title="")
            st.plotly_chart(fig, width='stretch')
        else:
            st.caption(t("admin.no_data"))


def _patients_table(patients) -> None:
    """Render the patients table."""
    if not patients:
        st.caption(t("admin.no_data"))
        return
    df = pd.DataFrame(patients)
    cols = [c for c in ["code", "name", "phone", "age", "pregnancy_week",
                        "division", "district", "blood_group", "created_at"]
            if c in df.columns]
    st.dataframe(df[cols], width='stretch', hide_index=True)


def _alerts_table(alerts) -> None:
    """Render the emergency alerts table."""
    if not alerts:
        st.caption(t("admin.no_data"))
        return
    df = pd.DataFrame(alerts)
    cols = [c for c in ["created_at", "patient_id", "reason", "sent_to",
                        "delivered"] if c in df.columns]
    st.dataframe(df[cols], width='stretch', hide_index=True)


def _donors_table() -> None:
    """Render the registered blood-donor list with an optional filter."""
    try:
        donors = db.search_donors()  # all donors
    except Exception:
        st.caption(t("admin.no_data"))
        return

    if not donors:
        st.caption(t("admin.no_data"))
        return

    df = pd.DataFrame(donors)

    # Quick blood-type filter for the admin.
    types = ["—"] + sorted(df["blood_type"].dropna().unique().tolist())
    pick = st.selectbox(t("blood.type"), types, key="admin_donor_filter")
    if pick != "—":
        df = df[df["blood_type"] == pick]

    cols = [c for c in ["name", "blood_type", "phone", "district", "created_at"]
            if c in df.columns]
    st.dataframe(df[cols], width='stretch', hide_index=True)


def _live_monitor() -> None:
    """Render the in-session live activity feed."""
    st.caption(t("admin.live_note"))
    feed = session.get_activity()
    if not feed:
        st.caption(t("admin.no_data"))
        return
    for ev in feed[:40]:
        icon = _KIND_ICON.get(ev["kind"], "•")
        st.markdown(
            f"<div class='mago-activity'>"
            f"<span class='mago-activity-time'>{ev['time']}</span> "
            f"{icon} <b>{ev['kind']}</b> — {ev['detail']}</div>",
            unsafe_allow_html=True,
        )


def render() -> None:
    """Render the admin dashboard (password-gated)."""
    page_header(t("admin.title"))

    if not _password_gate():
        return

    # ---- load data ----------------------------------------------------- #
    patients = db.list_patients()
    alerts = db.list_alerts()
    all_checkins: list = []
    for p in patients:
        all_checkins.extend(db.get_checkins(p["id"]))
    high_risk = sum(1 for c in all_checkins if (c.get("risk_level") == "HIGH"))

    st.caption(f"🗄️ {t('admin.backend')}: **{db.backend_name()}**")

    _kpis(patients, len(all_checkins), alerts, high_risk)
    _analytics(patients, all_checkins)

    tab1, tab2, tab3, tab4 = st.tabs(
        [t("admin.patients_tab"), t("admin.donors_tab"),
         t("admin.alerts_tab"), t("admin.live_tab")]
    )
    with tab1:
        _patients_table(patients)
    with tab2:
        _donors_table()
    with tab3:
        _alerts_table(alerts)
    with tab4:
        _live_monitor()
