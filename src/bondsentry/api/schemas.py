from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class ValuationRequest(BaseModel):
    scenario: str | None = None
    is_synthetic: bool = True
    isin: str | None = Field(default=None, pattern=r"^[A-Z]{2}[A-Z0-9]{9}[0-9]$")
    coupon_rate: float | None = Field(default=None, gt=0, lt=1)
    face_value: float | None = Field(default=None, gt=0)
    maturity_date: date | None = None
    valuation_date: date = date(2026, 6, 15)
    coupon_frequency: Literal["ANNUAL", "SEMIANNUAL", "QUARTERLY"] | None = None
    day_count: Literal["ACT/365F", "ACT/360", "ACT/ACT ISDA", "30E/360"] | None = None
    price_basis: Literal["CLEAN", "DIRTY"] | None = None
    instrument_type: Literal["FIXED_RATE_BULLET"] = "FIXED_RATE_BULLET"

    @model_validator(mode="after")
    def validate_mode(self):
        if not self.is_synthetic:
            raise ValueError("REAL_DATA_VALUATION_BLOCKED")
        if self.scenario is None and any(value is None for value in (self.isin, self.coupon_rate, self.face_value, self.maturity_date, self.coupon_frequency, self.day_count, self.price_basis)):
            raise ValueError("MISSING_SYNTHETIC_CONTRACTUAL_TERMS")
        return self


class ScenarioRequest(BaseModel):
    scenario: str
