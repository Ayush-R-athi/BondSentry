from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from bondsentry.instruments.bond_terms import BondTerms, Currency, RedemptionType


@dataclass(frozen=True)
class ComparableTarget:
    terms: BondTerms
    issuer: str
    sector: str
    rating: str | None
    seniority: str | None
    secured_status: str | None
    instrument_type: str = "FIXED_RATE_BULLET"


@dataclass(frozen=True)
class SyntheticPeer:
    isin: str
    issuer: str
    sector: str
    currency: Currency | str
    coupon_rate: float
    maturity_date: date
    remaining_maturity: float
    rating: str | None
    seniority: str | None
    secured_status: str | None
    redemption_type: RedemptionType
    instrument_type: str
    trade_date: date
    observed_yield: float
    observed_price: float
    trade_value: float
    synthetic_credit_spread: float | None
    is_synthetic: bool = True


@dataclass(frozen=True)
class PeerAssessment:
    peer: SyntheticPeer
    eligible: bool
    reasons: tuple[str, ...]
