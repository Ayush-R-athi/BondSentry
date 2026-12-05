"""Explicit rate-unit conversions; callers must declare units."""
from __future__ import annotations

import math

from .discounting import RateUnit, convert_rate


BASIS_POINT_IN_DECIMAL = 0.0001


def basis_points_to_decimal(value: float) -> float:
    if not math.isfinite(value): raise ValueError("basis points must be finite")
    return value * BASIS_POINT_IN_DECIMAL


def decimal_to_basis_points(value: float) -> float:
    if not math.isfinite(value): raise ValueError("decimal rate must be finite")
    return value / BASIS_POINT_IN_DECIMAL


__all__ = ["RateUnit", "convert_rate", "basis_points_to_decimal", "decimal_to_basis_points"]
