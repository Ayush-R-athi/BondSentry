from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import StrEnum
import re


class RejectionCode(StrEnum):
    MISSING_COUPON_RATE = "MISSING_COUPON_RATE"
    MISSING_MATURITY_DATE = "MISSING_MATURITY_DATE"
    UNSUPPORTED_DAY_COUNT = "UNSUPPORTED_DAY_COUNT"
    UNSUPPORTED_FREQUENCY = "UNSUPPORTED_FREQUENCY"
    UNSUPPORTED_REDEMPTION_TYPE = "UNSUPPORTED_REDEMPTION_TYPE"
    UNSUPPORTED_INSTRUMENT = "UNSUPPORTED_INSTRUMENT"
    INVALID_SCHEDULE = "INVALID_SCHEDULE"
    UNKNOWN_PRICE_BASIS = "UNKNOWN_PRICE_BASIS"


class InstrumentValidationError(ValueError):
    def __init__(self, code: RejectionCode, detail: str) -> None:
        self.code = code
        super().__init__(f"{code}: {detail}")


class Currency(StrEnum):
    INR = "INR"


class CouponFrequency(StrEnum):
    ANNUAL = "ANNUAL"
    SEMIANNUAL = "SEMIANNUAL"
    QUARTERLY = "QUARTERLY"

    @property
    def periods_per_year(self) -> int:
        return {self.ANNUAL: 1, self.SEMIANNUAL: 2, self.QUARTERLY: 4}[self]

    @property
    def months(self) -> int:
        return 12 // self.periods_per_year


class DayCountConvention(StrEnum):
    ACT_365F = "ACT/365F"
    ACT_360 = "ACT/360"
    ACT_ACT_ISDA = "ACT/ACT ISDA"
    THIRTY_E_360 = "30E/360"


class RedemptionType(StrEnum):
    BULLET = "BULLET"


class PriceBasis(StrEnum):
    CLEAN = "CLEAN"
    DIRTY = "DIRTY"


ISIN_PATTERN = re.compile(r"^[A-Z]{2}[A-Z0-9]{9}[0-9]$")


@dataclass(frozen=True)
class BondTerms:
    isin: str
    currency: Currency
    face_value: float
    annual_coupon_rate: float | None
    issue_date: date
    maturity_date: date | None
    coupon_frequency: CouponFrequency | None
    day_count: DayCountConvention | None
    redemption_type: RedemptionType
    settlement_date: date
    price_basis: PriceBasis | None

    def validate_supported(self) -> None:
        if not ISIN_PATTERN.match(self.isin):
            raise InstrumentValidationError(RejectionCode.UNSUPPORTED_INSTRUMENT, "ISIN must be a 12-character identifier")
        if self.currency is not Currency.INR:
            raise InstrumentValidationError(RejectionCode.UNSUPPORTED_INSTRUMENT, "only INR fixed-rate bonds are supported")
        if self.face_value <= 0:
            raise InstrumentValidationError(RejectionCode.UNSUPPORTED_INSTRUMENT, "face value must be positive")
        if self.annual_coupon_rate is None:
            raise InstrumentValidationError(RejectionCode.MISSING_COUPON_RATE, "coupon rate is required")
        if self.maturity_date is None:
            raise InstrumentValidationError(RejectionCode.MISSING_MATURITY_DATE, "maturity date is required")
        if self.maturity_date <= self.issue_date:
            raise InstrumentValidationError(RejectionCode.INVALID_SCHEDULE, "maturity must follow issue date")
        if self.coupon_frequency is None:
            raise InstrumentValidationError(RejectionCode.UNSUPPORTED_FREQUENCY, "coupon frequency is required")
        if self.day_count is None:
            raise InstrumentValidationError(RejectionCode.UNSUPPORTED_DAY_COUNT, "day-count convention is required")
        if self.redemption_type is not RedemptionType.BULLET:
            raise InstrumentValidationError(RejectionCode.UNSUPPORTED_REDEMPTION_TYPE, "only bullet redemption is supported")
        if self.price_basis is None:
            raise InstrumentValidationError(RejectionCode.UNKNOWN_PRICE_BASIS, "price basis must be explicit")


def parse_day_count(value: str | None) -> DayCountConvention | None:
    """Map only unambiguous source labels; notably, `30by360` is rejected."""
    if value is None or not value.strip():
        return None
    canonical = value.strip().upper().replace(" ", "")
    if canonical in {"ACTUALBY365", "ACT/365F", "ACT/365FIXED"}:
        return DayCountConvention.ACT_365F
    if canonical in {"ACT/360", "ACTUAL/360"}:
        return DayCountConvention.ACT_360
    if canonical in {"ACT/ACTISDA", "ACTUAL/ACTUALISDA"}:
        return DayCountConvention.ACT_ACT_ISDA
    if canonical in {"30E/360", "30E360"}:
        return DayCountConvention.THIRTY_E_360
    raise InstrumentValidationError(RejectionCode.UNSUPPORTED_DAY_COUNT, f"unrecognized or ambiguous source label: {value}")
