from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import date

from .bond_terms import BondTerms, InstrumentValidationError, RejectionCode


@dataclass(frozen=True)
class CouponPeriod:
    accrual_start: date
    accrual_end: date
    payment_date: date


def _add_months(value: date, months: int) -> date:
    index = value.year * 12 + value.month - 1 + months
    year, month_index = divmod(index, 12)
    month = month_index + 1
    return date(year, month, min(value.day, monthrange(year, month)[1]))


def generate_coupon_periods(terms: BondTerms, explicit_coupon_dates: tuple[date, ...] | None = None) -> tuple[CouponPeriod, ...]:
    terms.validate_supported()
    assert terms.maturity_date is not None and terms.coupon_frequency is not None
    if explicit_coupon_dates is not None:
        dates = explicit_coupon_dates
        if not dates or dates[-1] != terms.maturity_date or sorted(dates) != list(dates) or len(set(dates)) != len(dates):
            raise InstrumentValidationError(RejectionCode.INVALID_SCHEDULE, "explicit dates must be unique, ordered, and end at maturity")
        if dates[0] <= terms.issue_date:
            raise InstrumentValidationError(RejectionCode.INVALID_SCHEDULE, "first coupon must follow issue date")
    else:
        dates_back = [terms.maturity_date]
        cursor = terms.maturity_date
        while True:
            candidate = _add_months(cursor, -terms.coupon_frequency.months)
            if candidate <= terms.issue_date:
                break
            dates_back.append(candidate)
            cursor = candidate
        dates = tuple(reversed(dates_back))
    starts = (terms.issue_date,) + dates[:-1]
    return tuple(CouponPeriod(start, end, end) for start, end in zip(starts, dates, strict=True))
