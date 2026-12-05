from __future__ import annotations

from dataclasses import dataclass
from statistics import mean, median

from .calibration import CalibrationEpisode
from .conformal import SplitConformalCalibration


@dataclass(frozen=True)
class CoverageMetrics:
    nominal_coverage: float
    empirical_coverage: float | None
    coverage_denominator: int
    total_episodes: int
    eligible_predictions: int
    abstentions: int
    abstention_percentage: float
    mean_interval_width: float | None
    median_interval_width: float | None
    max_interval_width: float | None
    calibration_sample_size: int


def evaluate(episodes: tuple[CalibrationEpisode, ...], calibration: SplitConformalCalibration) -> CoverageMetrics:
    eligible = [row for row in episodes if row.prediction_status == "ELIGIBLE"]
    abstentions = len(episodes) - len(eligible)
    if not calibration.valid or calibration.quantile is None:
        return CoverageMetrics(calibration.nominal_coverage, None, 0, len(episodes), len(eligible), abstentions, abstentions / len(episodes) if episodes else 0.0, None, None, None, len(calibration.residuals))
    intervals = [calibration.interval(row.predicted_spread) for row in eligible]
    valid = [(row, interval) for row, interval in zip(eligible, intervals, strict=True) if interval.valid and interval.lower is not None and interval.upper is not None]
    widths = [interval.upper - interval.lower for _, interval in valid]
    covered = sum(interval.lower <= row.true_spread <= interval.upper for row, interval in valid)
    return CoverageMetrics(calibration.nominal_coverage, covered / len(valid) if valid else None, len(valid), len(episodes), len(eligible), abstentions, abstentions / len(episodes) if episodes else 0.0, mean(widths) if widths else None, median(widths) if widths else None, max(widths) if widths else None, len(calibration.residuals))
