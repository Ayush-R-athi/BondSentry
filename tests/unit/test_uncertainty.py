from dataclasses import replace

import pytest

from bondsentry.decisions.abstention import DecisionStatus, decide
from bondsentry.decisions.risk_policy import RiskPolicy
from bondsentry.uncertainty.calibration import fit_from_episodes, price_interval
from bondsentry.uncertainty.conformal import ConformalPolicy, fit_split_conformal
from bondsentry.uncertainty.diagnostics import evaluate
from bondsentry.uncertainty.synthetic_data import generate_episodes


def test_finite_sample_quantile_and_duplicate_residuals() -> None:
    calibration = fit_split_conformal([0.1, 0.2, 0.2, 0.4], 0.8, "test", ConformalPolicy(1))
    assert calibration.quantile == pytest.approx(0.4)  # k=ceil((4+1)*.8)=4
    duplicate = fit_split_conformal([0.1, 0.1, 0.1, 0.1], 0.8, "test", ConformalPolicy(1))
    assert duplicate.quantile == pytest.approx(0.1)


def test_k_greater_than_n_and_invalid_residuals_refuse_calibration() -> None:
    unavailable = fit_split_conformal([0.1, 0.2], 0.9, "test", ConformalPolicy(1))
    assert not unavailable.valid and unavailable.reason == "FINITE_SAMPLE_QUANTILE_UNAVAILABLE"
    assert not fit_split_conformal([], 0.8, "test", ConformalPolicy(1)).valid
    for residual in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            fit_split_conformal([residual], 0.8, "test", ConformalPolicy(1))


def test_spread_and_reversed_price_interval() -> None:
    calibration = fit_split_conformal([0.01] * 100, 0.8, "test")
    interval = calibration.interval(0.03)
    assert (interval.lower, interval.upper) == pytest.approx((0.02, 0.04))
    lower, upper, reason = price_interval(interval, lambda spread: 100 - spread * 1000)
    assert reason is None and lower == pytest.approx(60) and upper == pytest.approx(80)


def test_separate_seeds_reproducible_and_no_calibration_test_overlap() -> None:
    calibration_rows = generate_episodes(200, 11)
    evaluation_rows = generate_episodes(100, 12)
    assert calibration_rows == generate_episodes(200, 11)
    assert {row.episode_id for row in calibration_rows}.isdisjoint(row.episode_id for row in evaluation_rows)
    calibration = fit_from_episodes(calibration_rows, 0.9, "v1")
    before = calibration.residuals
    evaluate(evaluation_rows, calibration)
    assert calibration.residuals == before


def test_metrics_cover_widths_and_abstentions() -> None:
    rows = generate_episodes(100, 33, "sparse")
    calibration = fit_from_episodes(generate_episodes(200, 44), 0.8, "v1")
    metrics = evaluate(rows, calibration)
    assert metrics.total_episodes == 100
    assert metrics.abstentions > 0
    assert metrics.coverage_denominator == metrics.eligible_predictions
    assert metrics.mean_interval_width is not None and metrics.max_interval_width >= metrics.median_interval_width


def test_insufficient_calibration_abstains() -> None:
    decision = decide(eligible_count=3, effective_count=3, max_age_days=0, dispersion=0, relative_price_sensitivity=0, price=100, policy=RiskPolicy(), calibration_available=False, interval_valid=False)
    assert decision.status is DecisionStatus.ABSTAIN
    assert {"INSUFFICIENT_CALIBRATION", "INVALID_PREDICTION_INTERVAL"}.issubset(decision.reasons)
