from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from bondsentry.decisions.abstention import Decision, decide
from bondsentry.decisions.risk_policy import RiskPolicy
from bondsentry.synthetic_inference_demo import synthetic_target
from bondsentry.synthetic_peers import synthetic_peer_universe
from bondsentry.valuation.engine import _price, infer_synthetic_value

from .calibration import fit_from_episodes, price_interval
from .conformal import ConformalPolicy, PredictionInterval
from .diagnostics import CoverageMetrics, evaluate
from .synthetic_data import generate_episodes


@dataclass(frozen=True)
class UncertaintyExperiment:
    calibration_count: int
    evaluation_count: int
    intervals: dict[float, PredictionInterval]
    metrics: dict[float, CoverageMetrics]
    regime_metrics: dict[str, CoverageMetrics]
    price_intervals: dict[float, tuple[float | None, float | None, str | None]]
    decision: Decision


def run_synthetic_experiment() -> UncertaintyExperiment:
    calibration_rows = generate_episodes(200, seed=1701, regime="stable")
    evaluation_rows = generate_episodes(100, seed=90210, regime="stable")
    infer = infer_synthetic_value(synthetic_target(), synthetic_peer_universe(), date(2026, 6, 15))
    assert infer.estimated_spread is not None and infer.final_price is not None
    calibrations = {coverage: fit_from_episodes(calibration_rows, coverage, "synthetic-calibration-v1", ConformalPolicy(100)) for coverage in (0.8, 0.9)}
    intervals = {coverage: calibration.interval(infer.estimated_spread) for coverage, calibration in calibrations.items()}
    metrics = {coverage: evaluate(evaluation_rows, calibration) for coverage, calibration in calibrations.items()}
    target = synthetic_target()
    price_intervals = {coverage: price_interval(interval, lambda spread: _price(target, spread, date(2026, 6, 15))) for coverage, interval in intervals.items()}
    regime_metrics = {regime: evaluate(generate_episodes(100, seed=3000 + index, regime=regime), calibrations[0.9]) for index, regime in enumerate(("stable", "volatile", "heavy_tail", "shift", "stale", "sparse"))}
    p_low, p_high, failure = price_intervals[0.9]
    relative_width = (p_high - p_low) / infer.final_price if p_low is not None and p_high is not None else None
    # Preserve the Phase D stale-evidence warning while adding interval checks.
    decision = decide(eligible_count=len(infer.evidence["selected_peers"]), effective_count=infer.evidence["effective_peer_count"], max_age_days=15, dispersion=0.0, relative_price_sensitivity=0.0, price=infer.final_price, policy=RiskPolicy(), calibration_available=calibrations[0.9].valid, interval_valid=failure is None, relative_interval_width=relative_width)
    return UncertaintyExperiment(len(calibration_rows), len(evaluation_rows), intervals, metrics, regime_metrics, price_intervals, decision)
