"""Pure, public-response presentation helpers for the Streamlit dashboard."""
from __future__ import annotations

from bondsentry.dashboard.formatting import basis_points, display_date, inr, missing, percentage, reason_label


TABLE_DISPLAY_OPTIONS = {"hide_index": True}


def target_details(valuation: dict, evidence: dict) -> list[tuple[str, str]]:
    """Return only target fields that are present in the public response."""
    terms = valuation.get("target_instrument") or {}
    raw_details = (
        ("Synthetic target ID", valuation.get("target_isin"), missing),
        ("Valuation date", terms.get("valuation_date") or evidence.get("valuation_date"), display_date),
        ("Coupon rate", terms.get("coupon_rate"), percentage),
        ("Maturity", terms.get("maturity_date"), display_date),
        ("Face value (INR)", terms.get("face_value"), inr),
        ("Coupon frequency", terms.get("coupon_frequency"), reason_label),
        ("Day-count convention", terms.get("day_count"), missing),
    )
    return [(label, formatter(value)) for label, value, formatter in raw_details if value is not None]


def interval_details(valuation: dict, interval_type: str) -> list[tuple[str, str]]:
    """Format bounds from the current valuation only; never retain prior state."""
    if interval_type == "spread":
        interval = valuation.get("spread_interval")
        central = valuation.get("estimated_spread")
        if not interval or not interval.get("valid") or central is None:
            return []
        values, formatter = (interval.get("lower"), central, interval.get("upper")), basis_points
    elif interval_type == "price":
        interval = valuation.get("price_interval")
        central = valuation.get("fair_value")
        if not interval or central is None:
            return []
        values, formatter = (interval[0], central, interval[1]), inr
    else:
        raise ValueError("unknown interval type")
    if any(value is None for value in values):
        return []
    return [("Lower bound", formatter(values[0])), ("Central estimate", formatter(values[1])), ("Upper bound", formatter(values[2]))]


def metric_rows(values: dict[str, object]) -> list[dict[str, str]]:
    """Use explicit Metric/Value columns so dataframes need no Pandas index."""
    return [{"Metric": label, "Value": missing(value)} for label, value in values.items()]
