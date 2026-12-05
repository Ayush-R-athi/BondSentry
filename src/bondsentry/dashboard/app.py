from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from bondsentry.dashboard.formatting import SCENARIO_LABELS, basis_points, display_date, inr, missing, percentage, reason_label
from bondsentry.dashboard.presentation import TABLE_DISPLAY_OPTIONS, interval_details, metric_rows, target_details


st.set_page_config(page_title="BondSentry | Fixed-income valuation", page_icon=":material/account_balance:", layout="wide")


def api(base_url: str, path: str, method: str = "GET", payload: dict | None = None):
    request = Request(f"{base_url}{path}", data=json.dumps(payload).encode() if payload else None, method=method, headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode()), None
    except HTTPError as error:
        return None, f"API error {error.code}: {error.read().decode()}"
    except (URLError, TimeoutError) as error:
        return None, f"API unavailable: {error}"


def interval_figure(lower: float, estimate: float, upper: float, title: str, unit: str) -> go.Figure:
    figure = go.Figure()
    figure.add_trace(go.Scatter(x=[lower, upper], y=[title, title], mode="lines", line={"width": 8, "color": "#60A5FA"}, hovertemplate=f"%{{x:.2f}} {unit}<extra></extra>"))
    figure.add_trace(go.Scatter(x=[estimate], y=[title], mode="markers", marker={"size": 14, "color": "#FBBF24", "symbol": "diamond"}, name="Estimate", hovertemplate=f"Estimate: %{{x:.2f}} {unit}<extra></extra>"))
    figure.update_layout(title=title, showlegend=False, height=230, margin={"l": 20, "r": 20, "t": 45, "b": 20}, xaxis_title=unit, yaxis={"showticklabels": False})
    return figure


def status_panel(valuation: dict) -> None:
    reasons = ", ".join(reason_label(item) for item in valuation["decision_reasons"]) or "No active reasons"
    if valuation["decision_status"] == "APPROVED":
        st.success(reasons, title="APPROVED")
    elif valuation["decision_status"] == "WARNING":
        st.warning(reasons, title="WARNING")
    else:
        st.error(reasons, title="ABSTAIN")


with st.sidebar:
    st.title("BondSentry")
    st.caption("Illiquid Fixed-Income Valuation & Evidence Intelligence")
    base_url = st.text_input("API base URL", os.getenv("BONDSENTRY_API_URL", "http://127.0.0.1:8000"), key="api_base_url")
    health, health_error = api(base_url, "/health")
    if health_error:
        st.error("API unavailable", icon=":material/cloud_off:")
        st.caption(health_error)
    else:
        st.success("Connected to synthetic API", icon=":material/cloud_done:")
    scenarios, scenario_error = api(base_url, "/v1/scenarios")
    if scenario_error:
        st.error(scenario_error)
        st.stop()
    codes = scenarios["scenarios"]
    labels = [SCENARIO_LABELS.get(code, code) for code in codes]
    selected_label = st.selectbox("Synthetic scenario", labels, index=1 if len(labels) > 1 else 0, key="scenario")
    scenario = codes[labels.index(selected_label)]
    st.caption(f"Selected: {selected_label}")
    run = st.button("Run synthetic valuation", type="primary", icon=":material/play_arrow:", width="stretch")

if run or "valuation" not in st.session_state:
    with st.spinner("Requesting valuation from FastAPI…"):
        valuation, error = api(base_url, "/v1/scenarios/run", "POST", {"scenario": scenario})
    if error:
        st.error(error, title="Unable to run valuation")
        st.stop()
    evidence, evidence_error = api(base_url, f"/v1/valuations/{valuation['valuation_id']}/evidence")
    st.session_state.valuation = valuation
    st.session_state.evidence = evidence if not evidence_error else {}

valuation, evidence = st.session_state.valuation, st.session_state.evidence
st.title("BondSentry", anchor=False)
st.caption("Illiquid Fixed-Income Valuation & Evidence Intelligence")
st.info("SYNTHETIC DEMONSTRATION — NOT REAL MARKET VALUATION.", icon=":material/science:")

workspace, comparable, uncertainty, monitoring = st.tabs(["Valuation workspace", "Comparable evidence", "Uncertainty & stability", "Monitoring & audit"])

with workspace:
    status_panel(valuation)
    with st.container(border=True):
        st.subheader("Target instrument")
        details = target_details(valuation, evidence)
        for start in range(0, len(details), 3):
            for card, (label, value) in zip(st.columns(3), details[start : start + 3]):
                card.metric(label, value)
        st.caption("Target terms are shown only when present in the public response and originate from the current synthetic target input.")
    st.subheader("Valuation summary")
    cards = st.columns(3)
    cards[0].metric("Fair value (INR)", inr(valuation.get("fair_value")), border=True)
    cards[1].metric("Clean price (INR)", inr(valuation.get("estimated_clean_price")), border=True)
    cards[2].metric("Dirty price (INR)", inr(valuation.get("estimated_dirty_price")), border=True)
    cards = st.columns(3)
    cards[0].metric("Accrued interest (INR)", inr(valuation.get("accrued_interest")) if valuation.get("accrued_interest") is not None else "Not reported", help="Shown only when the API returns an actual contractual accrual calculation; it is never inferred from price equality.", border=True)
    cards[1].metric("Estimated spread", basis_points(valuation.get("estimated_spread")), border=True)
    cards[2].metric("Effective peer count", f"{valuation['effective_peer_count']:.2f}", border=True)
    if valuation["decision_status"] == "ABSTAIN":
        st.warning("No candidate price or price interval is displayed because this valuation abstained.")
    with st.container(border=True):
        st.subheader("Methodology")
        st.caption("Synthetic comparable-bond weighted-median spread estimation, synthetic NSS full revaluation, conformal intervals, and evidence-based decision policy.")
    st.download_button("Download public synthetic report", json.dumps(valuation, indent=2), "bondsentry_synthetic_valuation.json", "application/json", icon=":material/download:")

with comparable:
    selected = evidence.get("selected_peers", [])
    weights = {row["isin"]: row for row in evidence.get("weights", [])}
    rows = [{"Synthetic peer ID": f"Synthetic {peer['isin']}", "Issuer": peer.get("issuer"), "Maturity": display_date(peer.get("maturity_date")), "Rating": peer.get("rating"), "Observation date": display_date(peer.get("trade_date")), "Similarity": peer.get("similarity"), "Liquidity weight": weights.get(peer["isin"], {}).get("liquidity_weight"), "Recency weight": weights.get(peer["isin"], {}).get("recency_weight"), "Final weight": weights.get(peer["isin"], {}).get("normalized_weight"), "Spread (bps)": basis_points(peer.get("synthetic_spread"))} for peer in selected]
    summary = st.columns(4)
    summary[0].metric("Eligible peers", len(selected), border=True)
    summary[1].metric("Rejected peers", len(evidence.get("rejected_peers", [])), border=True)
    summary[2].metric("Effective peer count", f"{valuation['effective_peer_count']:.2f}", border=True)
    average_similarity = sum(peer["similarity"] for peer in selected) / len(selected) if selected else None
    summary[3].metric("Average similarity", "Not available" if average_similarity is None else f"{average_similarity:.3f}", border=True)
    with st.container(border=True):
        st.subheader("Selected synthetic peers")
        if rows:
            frame = pd.DataFrame(rows)
            st.dataframe(frame, width="stretch", alt="Selected synthetic peers with comparable weights and basis-point spread evidence.", column_config={"Similarity": st.column_config.NumberColumn(format="%.3f"), "Liquidity weight": st.column_config.NumberColumn(format="%.3f"), "Recency weight": st.column_config.NumberColumn(format="%.3f"), "Final weight": st.column_config.NumberColumn(format="%.4f")}, **TABLE_DISPLAY_OPTIONS)
            chart_frame = pd.DataFrame([{**row, "Spread decimal": peer.get("synthetic_spread")} for row, peer in zip(rows, selected)])
            st.plotly_chart(px.bar(chart_frame, x="Synthetic peer ID", y="Final weight", color="Spread decimal", title="Peer contribution to final synthetic estimate"), width="stretch", alt="Normalized contribution of each selected synthetic comparable peer.")
        else:
            st.info("No selected peer evidence is available.")
    with st.container(border=True):
        st.subheader("Rejected synthetic peers")
        rejected = evidence.get("rejected_peers", [])
        if rejected:
            for peer in rejected:
                with st.expander(f"Synthetic {peer['isin']} — {len(peer['reasons'])} exclusion reason(s)"):
                    for reason in peer["reasons"]:
                        st.caption(reason_label(reason))
        else:
            st.info("No rejected peers were returned.")

with uncertainty:
    calibration = evidence.get("calibration", {})
    metrics, metrics_error = api(base_url, "/v1/metrics")
    metric_90 = metrics.get("calibration", {}).get("0.9", {}) if metrics else {}
    st.caption("Global synthetic calibration experiment — global benchmark statistics are distinct from the current valuation's interval.")
    cards = st.columns(4)
    cards[0].metric("Nominal coverage", percentage(calibration.get("nominal_coverage")), border=True)
    cards[1].metric("Empirical held-out coverage", percentage(metric_90.get("empirical_coverage")), border=True)
    cards[2].metric("Calibration sample count", missing(calibration.get("sample_count")), border=True)
    cards[3].metric("Mean interval width", basis_points(metric_90.get("mean_interval_width")), border=True)
    spread_interval = valuation.get("spread_interval")
    price_interval = valuation.get("price_interval")
    spread_details = interval_details(valuation, "spread")
    price_details = interval_details(valuation, "price")
    if spread_details and spread_interval:
        st.subheader("Current valuation spread interval")
        for card, (label, value) in zip(st.columns(3), spread_details):
            card.metric(label, value, border=True)
        st.plotly_chart(interval_figure(spread_interval["lower"] * 10_000, valuation["estimated_spread"] * 10_000, spread_interval["upper"] * 10_000, "Synthetic spread prediction interval", "bps"), width="stretch", alt="Lower, central estimate, and upper synthetic spread bounds on one horizontal interval.")
    if price_details and price_interval:
        st.subheader("Current valuation price interval")
        for card, (label, value) in zip(st.columns(3), price_details):
            card.metric(label, value, border=True)
        st.plotly_chart(interval_figure(price_interval[0], valuation["fair_value"], price_interval[1], "Synthetic price prediction interval", "INR"), width="stretch", alt="Lower, central estimate, and upper synthetic price bounds on one horizontal interval.")
    if valuation["decision_status"] == "ABSTAIN":
        st.info("Prediction intervals are unavailable because this valuation abstained.")
    sensitivity = valuation.get("peer_sensitivity", {})
    st.subheader("Peer-removal sensitivity")
    sensitivity_cards = st.columns(3)
    sensitivity_cards[0].metric("Most influential peer", missing(sensitivity.get("most_influential_peer")), border=True)
    sensitivity_cards[1].metric("Spread impact", "Not available" if sensitivity.get("max_spread_sensitivity_bps") is None else f"{sensitivity['max_spread_sensitivity_bps']:.2f} bps", border=True)
    sensitivity_cards[2].metric("Price impact", inr(sensitivity.get("max_price_sensitivity")), border=True)
    if sensitivity.get("leave_one_out"):
        impacts = pd.DataFrame(sensitivity["leave_one_out"])
        st.plotly_chart(px.bar(impacts, x="isin", y="price_sensitivity", title="Leave-one-peer-out price impact"), width="stretch", alt="Price sensitivity after removing each selected synthetic comparable peer.")
    if metrics and metrics.get("regime_metrics"):
        regimes = pd.DataFrame([{"Market regime": reason_label(name), "Coverage": value["empirical_coverage"]} for name, value in metrics["regime_metrics"].items()])
        st.plotly_chart(px.bar(regimes, x="Market regime", y="Coverage", title="Synthetic calibration coverage by market regime"), width="stretch", alt="Synthetic calibration coverage differs across documented market-regime experiments.")
    with st.expander("Developer details"):
        st.json({"calibration": calibration, "peer_sensitivity": sensitivity, "metrics_error": metrics_error})

with monitoring:
    evidence_health = valuation.get("evidence_health") or {}
    retrospective = valuation.get("retrospective_health") or {}
    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.subheader("Inference-time evidence health")
            st.metric("Status", missing(evidence_health.get("status")))
            health_table = pd.DataFrame(metric_rows({"Peer observation age": evidence_health.get("peer_age_days"), "Effective peer count": evidence_health.get("effective_peer_count"), "Spread dispersion": evidence_health.get("dispersion"), "Minimum similarity": evidence_health.get("minimum_similarity"), "Relative peer sensitivity": evidence_health.get("relative_peer_sensitivity"), "Prediction interval width": evidence_health.get("relative_interval_width")}))
            st.dataframe(health_table, width="stretch", alt="Inference-time evidence health metrics for the current synthetic valuation.", **TABLE_DISPLAY_OPTIONS)
    with right:
        with st.container(border=True):
            st.subheader("Retrospective calibration health")
            st.caption("Available only after outcomes; it was not available at original valuation time.")
            st.metric("Status", missing(retrospective.get("status")))
            retrospective_table = pd.DataFrame(metric_rows({"Empirical coverage": percentage(retrospective.get("empirical_coverage")), "Nominal coverage": percentage(retrospective.get("nominal_coverage")), "Abstention percentage": percentage(retrospective.get("abstention_percentage"))}))
            st.dataframe(retrospective_table, width="stretch", alt="Retrospective synthetic calibration health metrics.", **TABLE_DISPLAY_OPTIONS)
    with st.container(border=True):
        st.subheader("Audit summary")
        audit = pd.DataFrame([{"Valuation ID": valuation.get("valuation_id"), "Model version": valuation.get("model_version"), "Configuration hash": valuation.get("configuration_version"), "Data classification": valuation.get("data_classification"), "Decision": valuation.get("decision_status"), "Reason codes": ", ".join(valuation.get("decision_reasons", [])) or "None"}])
        st.dataframe(audit, width="stretch", alt="Public audit summary for the current synthetic valuation.", column_config={"Valuation ID": st.column_config.TextColumn(width="large"), "Configuration hash": st.column_config.TextColumn(width="large"), "Reason codes": st.column_config.TextColumn(width="large")}, **TABLE_DISPLAY_OPTIONS)
    with st.expander("Audit identifiers"):
        st.code(valuation.get("configuration_version") or "Not available")
    with st.expander("Technical audit ledger"):
        st.json(evidence)
