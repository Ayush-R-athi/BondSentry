from __future__ import annotations

from datetime import date


SCENARIO_LABELS = {
    "A_RECENT_STABLE": "Recent Stable Evidence",
    "B_STALE_EVIDENCE": "Stale Market Evidence",
    "C_NO_ELIGIBLE_PEERS": "No Eligible Peers",
    "D_INSUFFICIENT_CALIBRATION": "Insufficient Calibration",
    "E_DOMINANT_PEER": "Dominant Comparable",
    "F_REGIME_SHIFT_MONITOR": "Market Regime Shift",
    "G_INVALID_TERMS": "Invalid Instrument Terms",
    "H_INVALID_CURVE": "Invalid Benchmark Curve",
}


def missing(value: object) -> str:
    return "Not available" if value is None else str(value)


def inr(value: float | None) -> str:
    return "Not available" if value is None else f"₹{value:,.2f}"


def basis_points(value: float | None, decimals: int = 1) -> str:
    return "Not available" if value is None else f"{value * 10_000:.{decimals}f} bps"


def percentage(value: float | None, decimals: int = 1) -> str:
    return "Not available" if value is None else f"{value * 100:.{decimals}f}%"


def display_date(value: str | None) -> str:
    if not value:
        return "Not available"
    try:
        return date.fromisoformat(value).strftime("%d %b %Y")
    except ValueError:
        return value


def reason_label(reason: str) -> str:
    return reason.replace("_", " ").title()
