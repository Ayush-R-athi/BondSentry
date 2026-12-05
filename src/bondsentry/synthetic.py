"""Deterministic, independently generated fixtures; never based on incoming data."""
from __future__ import annotations

import pandas as pd


def synthetic_trade_fixture() -> pd.DataFrame:
    return pd.DataFrame([
        {"Settlement Date": "2026-01-05", "ISIN": "IN0000000001", "Descriptor": "SYNTH A", "Trade Date": "2026-01-03", "Quantity": "10", "Nominal Value": "1000", "Weighted Average Price (Rs.)": "99.5", "Weighted Average Yield (%)": "7.1", "is_synthetic": True},
        {"Settlement Date": "2026-01-05", "ISIN": "IN0000000002", "Descriptor": "SYNTH B", "Trade Date": "2026-01-03", "Quantity": "12", "Nominal Value": "1200", "Weighted Average Price (Rs.)": "100.2", "Weighted Average Yield (%)": "6.9", "is_synthetic": True},
    ])


SYNTHETIC_NSS_PARAMETERS = {"beta0": 0.07, "beta1": -0.01, "beta2": 0.02, "beta3": -0.005, "tau1": 1.5, "tau2": 4.0, "is_synthetic": True}
