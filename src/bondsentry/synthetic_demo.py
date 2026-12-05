"""Deterministic synthetic demonstration. It has no relationship to real inputs."""
from __future__ import annotations

from dataclasses import asdict
from datetime import date

from bondsentry.curves.discounting import Compounding, FlatCurve, RateUnit
from bondsentry.curves.nss import nss_spot_rate
from bondsentry.instruments.bond_terms import BondTerms, CouponFrequency, Currency, DayCountConvention, PriceBasis, RedemptionType
from bondsentry.instruments.cashflows import accrued_interest, generate_cashflows
from bondsentry.instruments.schedules import generate_coupon_periods
from bondsentry.synthetic import SYNTHETIC_NSS_PARAMETERS


def _terms(isin: str, frequency: CouponFrequency, issue: date, maturity: date) -> BondTerms:
    return BondTerms(isin, Currency.INR, 1000.0, 0.08, issue, maturity, frequency, DayCountConvention.ACT_365F, RedemptionType.BULLET, date(2026, 6, 15), PriceBasis.DIRTY)


def run_synthetic_demo() -> dict[str, object]:
    bonds = {
        "annual": _terms("IN0000000001", CouponFrequency.ANNUAL, date(2024, 1, 1), date(2027, 1, 1)),
        "semiannual": _terms("IN0000000002", CouponFrequency.SEMIANNUAL, date(2024, 1, 1), date(2027, 1, 1)),
        "quarterly": _terms("IN0000000003", CouponFrequency.QUARTERLY, date(2024, 1, 1), date(2027, 1, 1)),
        "leap_year": _terms("IN0000000004", CouponFrequency.ANNUAL, date(2024, 2, 29), date(2028, 2, 29)),
        "stub": _terms("IN0000000005", CouponFrequency.SEMIANNUAL, date(2026, 1, 15), date(2027, 1, 1)),
    }
    spread = 0.0025
    output: dict[str, object] = {"label": "SYNTHETIC DEMONSTRATION — NOT REAL MARKET DATA", "is_synthetic": True, "curve": {"model": "synthetic NSS spot rate plus constant synthetic spread", "spread": spread, "rate_unit": "DECIMAL", "compounding": "ANNUAL_EFFECTIVE"}, "nss_parameters": SYNTHETIC_NSS_PARAMETERS, "bonds": {}}
    for name, terms in bonds.items():
        periods = generate_coupon_periods(terms)
        flows = generate_cashflows(terms, periods)
        rows = []
        for flow in flows:
            if flow.payment_date <= terms.settlement_date:
                continue
            time = (flow.payment_date - terms.settlement_date).days / 365.0
            synthetic_rate = nss_spot_rate(time, **{key: value for key, value in SYNTHETIC_NSS_PARAMETERS.items() if key != "is_synthetic"}) + spread
            curve = FlatCurve(synthetic_rate, RateUnit.DECIMAL, Compounding.ANNUAL_EFFECTIVE, date(2026, 6, 15), max_maturity=10)
            factor = curve.discount_factor(time, terms.settlement_date)
            rows.append({**asdict(flow), "synthetic_spot_rate": synthetic_rate, "discount_factor": factor, "present_value": flow.amount * factor})
        dirty = sum(row["present_value"] for row in rows)
        accrued = accrued_interest(terms, periods)
        output["bonds"][name] = {"is_synthetic": True, "cashflows": rows, "dirty_price": dirty, "accrued_interest": accrued, "clean_price": dirty - accrued}
    return output
