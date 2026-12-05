from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .models import ComparableTarget, PeerAssessment, SyntheticPeer


@dataclass(frozen=True)
class EligibilityPolicy:
    max_observation_age_days: int = 30
    min_remaining_maturity: float = 0.05


def assess_peer(target: ComparableTarget, peer: SyntheticPeer, valuation_date: date, policy: EligibilityPolicy) -> PeerAssessment:
    reasons: list[str] = []
    if not peer.is_synthetic:
        reasons.append("NON_SYNTHETIC_PEER_PROHIBITED")
    if peer.currency != target.terms.currency:
        reasons.append("CURRENCY_MISMATCH")
    if peer.instrument_type != target.instrument_type or peer.redemption_type.value != target.terms.redemption_type.value:
        reasons.append("INSTRUMENT_STRUCTURE_MISMATCH")
    if target.seniority is not None and peer.seniority != target.seniority:
        reasons.append("SENIORITY_MISMATCH")
    if target.secured_status is not None and peer.secured_status != target.secured_status:
        reasons.append("SECURITY_STATUS_MISMATCH")
    if target.rating is not None and peer.rating != target.rating:
        reasons.append("RATING_MISMATCH")
    if peer.remaining_maturity < policy.min_remaining_maturity:
        reasons.append("INVALID_REMAINING_MATURITY")
    age = (valuation_date - peer.trade_date).days
    if age < 0:
        reasons.append("FUTURE_OBSERVATION")
    elif age > policy.max_observation_age_days:
        reasons.append("STALE_OBSERVATION")
    if peer.synthetic_credit_spread is None:
        reasons.append("MISSING_SYNTHETIC_SPREAD")
    return PeerAssessment(peer, not reasons, tuple(reasons))


def discover_peers(target: ComparableTarget, peers: tuple[SyntheticPeer, ...], valuation_date: date, policy: EligibilityPolicy) -> tuple[PeerAssessment, ...]:
    return tuple(assess_peer(target, peer, valuation_date, policy) for peer in peers)
