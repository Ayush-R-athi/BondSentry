"""Pure Nelson-Siegel-Svensson spot-rate mathematics.

The function accepts rates in caller-declared units and returns the same units.
It is deliberately independent of any market-data source or curve eligibility.
"""
from __future__ import annotations

import math
from typing import Iterable

import numpy as np

from .discounting import RateUnit, convert_rate


def nss_spot_rate(maturity_years: float | Iterable[float], *, beta0: float, beta1: float, beta2: float, beta3: float, tau1: float, tau2: float, parameter_unit: RateUnit = RateUnit.DECIMAL, output_unit: RateUnit = RateUnit.DECIMAL) -> float | np.ndarray:
    values = (beta0, beta1, beta2, beta3, tau1, tau2)
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("NSS parameters must be finite")
    if tau1 <= 0 or tau2 <= 0:
        raise ValueError("tau1 and tau2 must be positive")
    m = np.asarray(maturity_years, dtype=float)
    if not np.all(np.isfinite(m)) or np.any(m < 0):
        raise ValueError("maturity_years must be finite and non-negative")

    def loading(x: np.ndarray) -> np.ndarray:
        result = np.ones_like(x, dtype=float)
        np.divide(-np.expm1(-x), x, out=result, where=x != 0)
        return result

    x1, x2 = m / tau1, m / tau2
    l1, l2 = loading(x1), loading(x2)
    result = beta0 + beta1 * l1 + beta2 * (l1 - np.exp(-x1)) + beta3 * (l2 - np.exp(-x2))
    if parameter_unit is not output_unit:
        result = result * (100.0 if parameter_unit is RateUnit.DECIMAL else 0.01)
    return float(result) if np.ndim(m) == 0 else result
