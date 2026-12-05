from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .bond_terms import BondTerms
from .day_count import year_fraction
from .schedules import CouponPeriod


@dataclass(frozen=True)
class CashFlow:
    payment_date: date
    accrual_start: date
    accrual_end: date
    year_fraction: float
    coupon_amount: float
    principal_amount: float

    @property
    def amount(self) -> float:
        return self.coupon_amount + self.principal_amount


def generate_cashflows(terms: BondTerms, periods: tuple[CouponPeriod, ...]) -> tuple[CashFlow, ...]:
    terms.validate_supported()
    assert terms.annual_coupon_rate is not None and terms.day_count is not None and terms.maturity_date is not None
    if not periods or periods[-1].payment_date != terms.maturity_date:
        raise ValueError("periods must end at contractual maturity")
    cashflows = tuple(CashFlow(period.payment_date, period.accrual_start, period.accrual_end, year_fraction(period.accrual_start, period.accrual_end, terms.day_count), terms.face_value * terms.annual_coupon_rate * year_fraction(period.accrual_start, period.accrual_end, terms.day_count), terms.face_value if period.payment_date == terms.maturity_date else 0.0) for period in periods)
    if sum(flow.principal_amount > 0 for flow in cashflows) != 1:
        raise ValueError("principal must be paid exactly once")
    return cashflows


def accrued_interest(terms: BondTerms, periods: tuple[CouponPeriod, ...], settlement: date | None = None) -> float:
    terms.validate_supported()
    assert terms.annual_coupon_rate is not None and terms.day_count is not None
    as_of = settlement or terms.settlement_date
    for period in periods:
        if period.accrual_start <= as_of < period.accrual_end:
            return terms.face_value * terms.annual_coupon_rate * year_fraction(period.accrual_start, as_of, terms.day_count)
    return 0.0
