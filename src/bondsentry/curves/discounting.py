from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import StrEnum
import math


class CurveError(ValueError):
    pass


class RateUnit(StrEnum):
    DECIMAL = "DECIMAL"
    PERCENT = "PERCENT"


class Compounding(StrEnum):
    CONTINUOUS = "CONTINUOUS"
    ANNUAL_EFFECTIVE = "ANNUAL_EFFECTIVE"
    PERIODIC = "PERIODIC"


def convert_rate(rate: float, from_unit: RateUnit, to_unit: RateUnit) -> float:
    if not math.isfinite(rate):
        raise CurveError("rate must be finite")
    if from_unit is to_unit:
        return rate
    return rate / 100.0 if from_unit is RateUnit.PERCENT else rate * 100.0


@dataclass(frozen=True)
class FlatCurve:
    rate: float
    rate_unit: RateUnit
    compounding: Compounding
    curve_date: date
    min_maturity: float = 0.0
    max_maturity: float = 100.0
    periods_per_year: int | None = None

    def discount_factor(self, maturity_years: float, valuation_date: date) -> float:
        if self.curve_date > valuation_date:
            raise CurveError("FUTURE_CURVE_DATE")
        if not math.isfinite(maturity_years) or not self.min_maturity <= maturity_years <= self.max_maturity:
            raise CurveError("maturity outside permitted curve range")
        rate = convert_rate(self.rate, self.rate_unit, RateUnit.DECIMAL)
        if self.compounding is Compounding.CONTINUOUS:
            discount = math.exp(-rate * maturity_years)
        elif self.compounding is Compounding.ANNUAL_EFFECTIVE:
            if 1 + rate <= 0:
                raise CurveError("invalid annual-effective rate")
            discount = (1 + rate) ** (-maturity_years)
        elif self.compounding is Compounding.PERIODIC:
            if self.periods_per_year is None or self.periods_per_year <= 0 or 1 + rate / self.periods_per_year <= 0:
                raise CurveError("invalid periodic compounding configuration")
            discount = (1 + rate / self.periods_per_year) ** (-self.periods_per_year * maturity_years)
        else:
            raise CurveError("unknown compounding")
        if not math.isfinite(discount) or discount <= 0:
            raise CurveError("invalid discount factor")
        return discount
