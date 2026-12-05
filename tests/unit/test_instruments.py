from datetime import date

import pytest

from bondsentry.instruments.bond_terms import BondTerms, CouponFrequency, Currency, DayCountConvention, InstrumentValidationError, PriceBasis, RedemptionType, parse_day_count
from bondsentry.instruments.cashflows import accrued_interest, generate_cashflows
from bondsentry.instruments.day_count import year_fraction
from bondsentry.instruments.schedules import generate_coupon_periods


def bond(**overrides: object) -> BondTerms:
    values: dict[str, object] = dict(isin="IN0000000001", currency=Currency.INR, face_value=1000.0, annual_coupon_rate=0.08, issue_date=date(2024, 1, 31), maturity_date=date(2026, 1, 31), coupon_frequency=CouponFrequency.SEMIANNUAL, day_count=DayCountConvention.ACT_365F, redemption_type=RedemptionType.BULLET, settlement_date=date(2024, 4, 30), price_basis=PriceBasis.DIRTY)
    values.update(overrides)
    return BondTerms(**values)  # type: ignore[arg-type]


def test_actual_source_day_count_mapping_and_ambiguous_rejection() -> None:
    assert parse_day_count("ACTUALby365") is DayCountConvention.ACT_365F
    with pytest.raises(InstrumentValidationError, match="UNSUPPORTED_DAY_COUNT"):
        parse_day_count("30by360")


def test_day_count_boundaries() -> None:
    assert year_fraction(date(2024, 2, 28), date(2024, 3, 1), DayCountConvention.ACT_365F) == pytest.approx(2 / 365)
    assert year_fraction(date(2023, 12, 31), date(2024, 1, 1), DayCountConvention.ACT_ACT_ISDA) == pytest.approx(1 / 365)
    assert year_fraction(date(2024, 1, 31), date(2024, 2, 29), DayCountConvention.THIRTY_E_360) == pytest.approx(29 / 360)
    assert year_fraction(date(2024, 1, 1), date(2024, 1, 1), DayCountConvention.ACT_365F) == 0
    with pytest.raises(InstrumentValidationError):
        year_fraction(date(2024, 2, 1), date(2024, 1, 1), DayCountConvention.ACT_365F)


def test_schedule_month_end_cashflow_and_principal_once() -> None:
    terms = bond()
    periods = generate_coupon_periods(terms)
    assert [period.payment_date for period in periods] == [date(2024, 7, 31), date(2025, 1, 31), date(2025, 7, 31), date(2026, 1, 31)]
    flows = generate_cashflows(terms, periods)
    assert sum(flow.principal_amount for flow in flows) == 1000
    assert sum(flow.principal_amount > 0 for flow in flows) == 1
    assert flows[-1].coupon_amount > 0


def test_explicit_stub_period_and_accrual() -> None:
    terms = bond(issue_date=date(2024, 1, 15), maturity_date=date(2025, 1, 1))
    periods = generate_coupon_periods(terms, (date(2024, 7, 1), date(2025, 1, 1)))
    assert periods[0].accrual_start == date(2024, 1, 15)
    assert accrued_interest(terms, periods, date(2024, 4, 15)) > 0


def test_missing_contractual_term_fails_closed() -> None:
    with pytest.raises(InstrumentValidationError, match="MISSING_COUPON_RATE"):
        generate_coupon_periods(bond(annual_coupon_rate=None))
