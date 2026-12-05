from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
import math

from .risk_policy import RiskPolicy


class DecisionStatus(StrEnum):
    APPROVED = "APPROVED"
    WARNING = "WARNING"
    ABSTAIN = "ABSTAIN"


@dataclass(frozen=True)
class Decision:
    status: DecisionStatus
    reasons: tuple[str, ...]


def decide(*, eligible_count: int, effective_count: float, max_age_days: int, dispersion: float, relative_price_sensitivity: float, price: float | None, policy: RiskPolicy, calibration_available: bool | None = None, interval_valid: bool | None = None, relative_interval_width: float | None = None) -> Decision:
    abstain: list[str] = []
    if eligible_count == 0: abstain.append("NO_ELIGIBLE_PEERS")
    if effective_count <= 0: abstain.append("ZERO_EFFECTIVE_PEER_COUNT")
    if price is None or not math.isfinite(price) or price <= 0: abstain.append("INVALID_NUMERICAL_RESULT")
    if calibration_available is False: abstain.append("INSUFFICIENT_CALIBRATION")
    if interval_valid is False: abstain.append("INVALID_PREDICTION_INTERVAL")
    if abstain: return Decision(DecisionStatus.ABSTAIN, tuple(abstain))
    warnings: list[str] = []
    if effective_count < policy.min_effective_peer_count: warnings.append("LOW_EFFECTIVE_PEER_COUNT")
    if max_age_days > policy.max_observation_age_days: warnings.append("STALE_MARKET_EVIDENCE")
    if dispersion > policy.max_weighted_dispersion: warnings.append("HIGH_PEER_DISPERSION")
    if relative_price_sensitivity > policy.max_relative_price_sensitivity: warnings.append("HIGH_PEER_SENSITIVITY")
    if relative_interval_width is not None and relative_interval_width > policy.max_relative_interval_width: warnings.append("WIDE_PREDICTION_INTERVAL")
    return Decision(DecisionStatus.WARNING if warnings else DecisionStatus.APPROVED, tuple(warnings))
