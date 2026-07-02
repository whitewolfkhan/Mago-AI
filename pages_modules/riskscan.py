"""
pages_modules/riskscan.py
=========================

Mago RiskScan — maternal risk assessment dashboard.

Collects vitals, runs the rule-based engine and presents a colour-coded result
with a Plotly gauge, explanations, recommended action and follow-up. A High Risk
result also surfaces a shortcut to the referral page.
"""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from services.risk_engine import (
    RISK_META,
    RiskInput,
    RiskLevel,
    assess_risk,
)
from utils.i18n import t
from utils.ui import bi, page_header


def _gauge(level: RiskLevel) -> go.Figure:
    """Build a coral/amber/red risk gauge for the given level."""
    value = {RiskLevel.LOW: 1, RiskLevel.MODERATE: 2, RiskLevel.HIGH: 3}[level]
    color = RISK_META[level]["color"]
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number={"valueformat": "", "font": {"size": 1, "color": "rgba(0,0,0,0)"}},
            gauge={
                "axis": {
                    "range": [0, 3],
                    "tickvals": [0.5, 1.5, 2.5],
                    "ticktext": ["🟢", "🟡", "🔴"],
                    "tickfont": {"size": 22},
                },
                "bar": {"color": color, "thickness": 0.35},
                "steps": [
                    {"range": [0, 1], "color": "#E6F7EE"},
                    {"range": [1, 2], "color": "#FFF4E0"},
                    {"range": [2, 3], "color": "#FDE6E6"},
                ],
                "threshold": {
                    "line": {"color": color, "width": 6},
                    "thickness": 0.8,
                    "value": value,
                },
            },
        )
    )
    fig.update_layout(
        height=240,
        margin=dict(l=20, r=20, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def render() -> None:
    """Render the Mago RiskScan dashboard."""
    page_header(t("risk.title"), t("risk.subtitle"))

    with st.form("riskscan_form"):
        c1, c2 = st.columns(2)
        with c1:
            systolic = st.number_input(
                t("risk.bp_sys"), min_value=70, max_value=220, value=120, step=1
            )
            glucose = st.number_input(
                t("risk.glucose"),
                min_value=2.0,
                max_value=20.0,
                value=4.8,
                step=0.1,
                format="%.1f",
            )
            weight_gain = st.number_input(
                t("risk.weight_gain"),
                min_value=0.0,
                max_value=40.0,
                value=8.0,
                step=0.5,
                format="%.1f",
            )
        with c2:
            diastolic = st.number_input(
                t("risk.bp_dia"), min_value=40, max_value=140, value=80, step=1
            )
            week = st.slider(t("risk.week"), min_value=1, max_value=42, value=28)
            fetal = st.number_input(
                t("risk.fetal"), min_value=0, max_value=50, value=10, step=1
            )

        submitted = st.form_submit_button(
            t("risk.assess"), width='stretch', type="primary"
        )

    if not submitted:
        return

    result = assess_risk(
        RiskInput(
            systolic=int(systolic),
            diastolic=int(diastolic),
            glucose=float(glucose),
            week=int(week),
            weight_gain=float(weight_gain),
            fetal_movements=int(fetal),
        )
    )

    meta = RISK_META[result.level]
    color = meta["color"]
    label = f"{meta['emoji']} {t(meta['key'])}"

    st.markdown(
        f"<div class='mago-section-title'>{t('risk.result')}</div>",
        unsafe_allow_html=True,
    )

    gauge_col, text_col = st.columns([1, 1.3])
    with gauge_col:
        st.plotly_chart(_gauge(result.level), width='stretch')
    with text_col:
        st.markdown(
            f"""
            <div class="mago-risk-banner" style="background:{color}1A;
                 border-left:6px solid {color};">
                <div class="mago-risk-level" style="color:{color};">{label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ---- Why? — clear checkmark breakdown ------------------------------ #
    reasons_html = "".join(
        f"<div class='mago-why-item'><span class='mago-why-check'>✔</span>"
        f"<span>{bi(r)}</span></div>"
        for r in result.reasons
    )
    st.markdown(
        f"""
        <div class="mago-card mago-why-card">
            <div class="mago-card-title">🔎 {t('risk.why')}</div>
            <div class="mago-why-list">{reasons_html}</div>
            <div class="mago-why-overall" style="color:{color};
                 border-top:1px dashed var(--border);">
                {t('risk.overall')}: <b>{meta['emoji']} {t(meta['key'])}</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    a_col, f_col = st.columns(2)
    with a_col:
        st.markdown(
            f"""
            <div class="mago-card" style="border-left:5px solid {color};">
                <div class="mago-card-title">✅ {t('risk.action')}</div>
                <div class="mago-card-body">{bi(result.action)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with f_col:
        st.markdown(
            f"""
            <div class="mago-card">
                <div class="mago-card-title">📌 {t('risk.followup')}</div>
                <div class="mago-card-body">{bi(result.followup)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ---- High-risk shortcut to referral -------------------------------- #
    if result.level == RiskLevel.HIGH:
        st.error(f"🚨 {bi(result.action)}")
        if st.button(f"🏥 {t('nav.referral')}", width='stretch'):
            st.session_state["page"] = "referral"
            st.session_state["high_risk_referral"] = True
            st.rerun()
