"""Deterministic, fabricated peer universe for engineering tests only."""
from __future__ import annotations

from datetime import date, timedelta
import random

from bondsentry.instruments.bond_terms import Currency, RedemptionType
from bondsentry.peers.models import SyntheticPeer


def synthetic_peer_universe() -> tuple[SyntheticPeer, ...]:
    rng = random.Random(20261204)
    valuation_date = date(2026, 6, 15)
    peers = []
    for index in range(16):
        rating = "AA" if index < 11 else ("A" if index < 14 else "AAA")
        maturity = 2.0 + rng.random() * 4.0
        spread = 0.010 + rng.random() * 0.008
        peers.append(SyntheticPeer(
            isin=f"IN0000000{index:03d}", issuer=("Synth Bank" if index % 4 == 0 else f"Synth Issuer {index % 5}"), sector=("FINANCIAL" if index % 3 else "INFRASTRUCTURE"), currency=Currency.INR if index != 13 else "USD", coupon_rate=0.065 + rng.random() * 0.03, maturity_date=valuation_date + timedelta(days=round(maturity * 365)), remaining_maturity=maturity, rating=rating, seniority="SENIOR_UNSECURED" if index != 12 else "SUBORDINATED", secured_status="UNSECURED", redemption_type=RedemptionType.BULLET, instrument_type="FIXED_RATE_BULLET" if index != 14 else "FLOATING_RATE", trade_date=valuation_date - timedelta(days=(index * 3 if index != 15 else 45)), observed_yield=0.07 + spread, observed_price=98.0 + rng.random() * 4, trade_value=100_000 + rng.random() * 15_000_000, synthetic_credit_spread=spread if index != 11 else None, is_synthetic=True,
        ))
    return tuple(peers)
