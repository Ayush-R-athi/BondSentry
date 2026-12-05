from datetime import date

import pytest

from bondsentry.curves.discounting import Compounding, CurveError, FlatCurve, RateUnit
from bondsentry.instruments.bond_terms import CouponFrequency, PriceBasis
from bondsentry.instruments.cashflows import accrued_interest, generate_cashflows
from bondsentry.instruments.schedules import generate_coupon_periods
from bondsentry.synthetic_demo import _terms, run_synthetic_demo
from bondsentry.valuation.yield_solver import price_from_yield, yield_from_price


def test_discount_factors_and_future_curve_rejection() -> None:
    curve = FlatCurve(7.0, RateUnit.PERCENT, Compounding.ANNUAL_EFFECTIVE, date(2025, 1, 1))
    assert 0 < curve.discount_factor(2, date(2025, 1, 1)) < 1
    with pytest.raises(CurveError, match="FUTURE_CURVE_DATE"):
        curve.discount_factor(1, date(2024, 12, 31))


def test_yield_price_round_trip_monotonicity_and_clean_dirty() -> None:
    terms = _terms("IN0000000001", CouponFrequency.SEMIANNUAL, date(2024, 1, 1), date(2027, 1, 1))
    periods = generate_coupon_periods(terms)
    flows = generate_cashflows(terms, periods)
    accrued = accrued_interest(terms, periods)
    dirty = price_from_yield(flows, terms.settlement_date, 0.075, 2, PriceBasis.DIRTY, accrued)
    clean = price_from_yield(flows, terms.settlement_date, 0.075, 2, PriceBasis.CLEAN, accrued)
    assert dirty == pytest.approx(clean + accrued)
    assert price_from_yield(flows, terms.settlement_date, 0.08, 2, PriceBasis.DIRTY) < dirty
    assert yield_from_price(flows, terms.settlement_date, dirty, 2, PriceBasis.DIRTY, accrued) == pytest.approx(0.075)


def test_synthetic_demo_is_deterministic_and_labelled() -> None:
    first, second = run_synthetic_demo(), run_synthetic_demo()
    assert first == second
    assert first["label"] == "SYNTHETIC DEMONSTRATION — NOT REAL MARKET DATA"
    assert first["is_synthetic"] is True
