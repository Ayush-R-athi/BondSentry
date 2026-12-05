from __future__ import annotations

from datetime import date

from bondsentry.instruments.bond_terms import BondTerms, CouponFrequency, Currency, DayCountConvention, PriceBasis, RedemptionType
from bondsentry.peers.models import ComparableTarget
from bondsentry.synthetic_peers import synthetic_peer_universe
from bondsentry.valuation.engine import infer_synthetic_value


def synthetic_target() -> ComparableTarget:
    terms = BondTerms("IN0000000999", Currency.INR, 1000, 0.08, date(2024, 6, 15), date(2030, 6, 15), CouponFrequency.SEMIANNUAL, DayCountConvention.ACT_365F, RedemptionType.BULLET, date(2026, 6, 15), PriceBasis.DIRTY)
    return ComparableTarget(terms, "Synth Target", "FINANCIAL", "AA", "SENIOR_UNSECURED", "UNSECURED")


def run() -> object:
    return infer_synthetic_value(synthetic_target(), synthetic_peer_universe(), date(2026, 6, 15))
