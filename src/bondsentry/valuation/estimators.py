from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class EstimatorResult:
    weighted_median: float
    weighted_mean: float
    weighted_absolute_deviation: float
    outlier_isins: tuple[str, ...]


def weighted_median(values_and_weights: tuple[tuple[float, float], ...]) -> float:
    if not values_and_weights:
        raise ValueError("NO_USABLE_MARKET_EVIDENCE")
    if any(not math.isfinite(value) or not math.isfinite(weight) or weight < 0 for value, weight in values_and_weights):
        raise ValueError("invalid value or weight")
    total = sum(weight for _, weight in values_and_weights)
    if total <= 0:
        raise ValueError("ZERO_TOTAL_WEIGHT")
    cumulative = 0.0
    for value, weight in sorted(values_and_weights):
        cumulative += weight / total
        if cumulative >= 0.5:
            return value
    return sorted(values_and_weights)[-1][0]


def estimate_spread(values: tuple[tuple[str, float, float], ...]) -> EstimatorResult:
    median = weighted_median(tuple((spread, weight) for _, spread, weight in values))
    total = sum(weight for _, _, weight in values)
    mean = sum(spread * weight for _, spread, weight in values) / total
    wad = sum(abs(spread - median) * weight for _, spread, weight in values) / total
    outliers = tuple(isin for isin, spread, _ in values if wad > 0 and abs(spread - median) > 3 * wad)
    return EstimatorResult(median, mean, wad, outliers)
