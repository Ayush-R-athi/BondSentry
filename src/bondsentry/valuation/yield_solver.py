from __future__ import annotations

from datetime import date
import math

from scipy.optimize import brentq

from bondsentry.instruments.bond_terms import PriceBasis, RejectionCode, InstrumentValidationError
from bondsentry.instruments.cashflows import CashFlow


def price_from_yield(cashflows: tuple[CashFlow, ...], settlement: date, annual_yield: float, periods_per_year: int, price_basis: PriceBasis | None, accrued: float = 0.0) -> float:
    if price_basis is None:
        raise InstrumentValidationError(RejectionCode.UNKNOWN_PRICE_BASIS, "price basis is required")
    if not math.isfinite(annual_yield) or periods_per_year <= 0 or 1 + annual_yield / periods_per_year <= 0:
        raise ValueError("invalid yield or frequency")
    dirty = sum(flow.amount / (1 + annual_yield / periods_per_year) ** (periods_per_year * ((flow.payment_date - settlement).days / 365.0)) for flow in cashflows if flow.payment_date > settlement)
    return dirty if price_basis is PriceBasis.DIRTY else dirty - accrued


def yield_from_price(cashflows: tuple[CashFlow, ...], settlement: date, observed_price: float, periods_per_year: int, price_basis: PriceBasis | None, accrued: float = 0.0, tolerance: float = 1e-10) -> float:
    if not math.isfinite(observed_price) or observed_price <= 0:
        raise ValueError("observed price must be finite and positive")
    def residual(value: float) -> float:
        return price_from_yield(cashflows, settlement, value, periods_per_year, price_basis, accrued) - observed_price
    try:
        return float(brentq(residual, -0.99 * periods_per_year, 10.0, xtol=tolerance, rtol=tolerance, maxiter=200))
    except ValueError as error:
        raise ValueError("yield root not bracketed") from error
