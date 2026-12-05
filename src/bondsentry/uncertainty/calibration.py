from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .conformal import ConformalPolicy, SplitConformalCalibration, fit_split_conformal


@dataclass(frozen=True)
class CalibrationEpisode:
    episode_id: str
    target_id: str
    true_spread: float
    predicted_spread: float
    peer_count: int
    effective_peer_count: float
    liquidity_category: str
    market_regime: str
    prediction_status: str
    is_synthetic: bool = True

    @property
    def residual(self) -> float:
        return abs(self.true_spread - self.predicted_spread)


def fit_from_episodes(episodes: Iterable[CalibrationEpisode], nominal_coverage: float, dataset_version: str, policy: ConformalPolicy = ConformalPolicy()) -> SplitConformalCalibration:
    rows = tuple(episodes)
    if any(not row.is_synthetic for row in rows):
        raise ValueError("NON_SYNTHETIC_CALIBRATION_PROHIBITED")
    residuals = [row.residual for row in rows if row.prediction_status == "ELIGIBLE"]
    return fit_split_conformal(residuals, nominal_coverage, dataset_version, policy)


def price_interval(interval, reprice):
    if not interval.valid or interval.lower is None or interval.upper is None:
        return None, None, interval.reason or "INVALID_INTERVAL"
    try:
        lower = reprice(interval.upper)  # price decreases as spread increases
        upper = reprice(interval.lower)
    except (ValueError, ArithmeticError) as error:
        return None, None, f"PRICE_TRANSFORMATION_FAILED:{error}"
    if not all(isinstance(value, (int, float)) and value == value and abs(value) != float("inf") for value in (lower, upper)) or lower > upper:
        return None, None, "INVALID_PRICE_INTERVAL"
    return float(lower), float(upper), None
