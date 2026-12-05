from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from bondsentry.valuation.estimators import weighted_median


@dataclass(frozen=True)
class InfluenceResult:
    isin: str
    spread_without_peer: float
    price_without_peer: float
    spread_sensitivity: float
    price_sensitivity: float


def leave_one_out(values: tuple[tuple[str, float, float], ...], full_spread: float, full_price: float, price_for_spread: Callable[[float], float]) -> tuple[InfluenceResult, ...]:
    results = []
    for isin, _, _ in values:
        remaining = tuple(item for item in values if item[0] != isin)
        if not remaining:
            continue
        spread = weighted_median(tuple((value, weight) for _, value, weight in remaining))
        price = price_for_spread(spread)
        results.append(InfluenceResult(isin, spread, price, abs(full_spread - spread), abs(full_price - price)))
    return tuple(results)
