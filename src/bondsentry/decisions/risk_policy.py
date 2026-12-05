from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RiskPolicy:
    min_effective_peer_count: float = 2.0
    warning_effective_peer_count: float = 3.0
    max_observation_age_days: int = 14
    max_weighted_dispersion: float = 0.015
    max_relative_price_sensitivity: float = 0.03
    max_relative_interval_width: float = 0.10
    # Prototype engineering choices only; not Yubi, SEBI, or regulatory policy.
