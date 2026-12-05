from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ConformalPolicy:
    min_calibration_samples: int = 100  # Prototype engineering policy, not a market standard.


@dataclass(frozen=True)
class PredictionInterval:
    nominal_coverage: float
    calibration_sample_count: int
    quantile: float | None
    lower: float | None
    upper: float | None
    calibration_dataset_version: str
    calibration_method: str
    valid: bool
    reason: str | None = None


@dataclass(frozen=True)
class SplitConformalCalibration:
    nominal_coverage: float
    residuals: tuple[float, ...]
    quantile: float | None
    dataset_version: str
    valid: bool
    reason: str | None = None

    def interval(self, prediction: float) -> PredictionInterval:
        if not self.valid or self.quantile is None:
            return PredictionInterval(self.nominal_coverage, len(self.residuals), None, None, None, self.dataset_version, "split_conformal_absolute_residual", False, self.reason)
        if not math.isfinite(prediction):
            return PredictionInterval(self.nominal_coverage, len(self.residuals), self.quantile, None, None, self.dataset_version, "split_conformal_absolute_residual", False, "NON_FINITE_PREDICTION")
        return PredictionInterval(self.nominal_coverage, len(self.residuals), self.quantile, prediction - self.quantile, prediction + self.quantile, self.dataset_version, "split_conformal_absolute_residual", True)


def fit_split_conformal(residuals: list[float] | tuple[float, ...], nominal_coverage: float, dataset_version: str, policy: ConformalPolicy = ConformalPolicy()) -> SplitConformalCalibration:
    if not 0 < nominal_coverage < 1:
        raise ValueError("nominal coverage must be between zero and one")
    if any(not math.isfinite(value) or value < 0 for value in residuals):
        raise ValueError("residuals must be finite and non-negative")
    ordered = tuple(sorted(residuals))
    if len(ordered) < policy.min_calibration_samples:
        return SplitConformalCalibration(nominal_coverage, ordered, None, dataset_version, False, "INSUFFICIENT_CALIBRATION")
    k = math.ceil((len(ordered) + 1) * nominal_coverage)
    if k > len(ordered):
        return SplitConformalCalibration(nominal_coverage, ordered, None, dataset_version, False, "FINITE_SAMPLE_QUANTILE_UNAVAILABLE")
    return SplitConformalCalibration(nominal_coverage, ordered, ordered[k - 1], dataset_version, True)
