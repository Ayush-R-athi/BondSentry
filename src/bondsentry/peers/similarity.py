from __future__ import annotations

from dataclasses import dataclass

from .models import ComparableTarget, SyntheticPeer


@dataclass(frozen=True)
class SimilarityPolicy:
    maturity_tolerance_years: float = 5.0


@dataclass(frozen=True)
class SimilarityResult:
    score: float
    contributions: dict[str, float]


def calculate_similarity(target: ComparableTarget, peer: SyntheticPeer, policy: SimilarityPolicy) -> SimilarityResult:
    target_maturity = (target.terms.maturity_date - target.terms.settlement_date).days / 365.0 if target.terms.maturity_date else 0.0
    maturity = max(0.0, 1.0 - abs(target_maturity - peer.remaining_maturity) / policy.maturity_tolerance_years)
    contributions = {
        "maturity": maturity,
        "rating": 1.0 if target.rating is not None and target.rating == peer.rating else 0.0,
        "sector": 1.0 if target.sector == peer.sector else 0.0,
        "issuer": 1.0 if target.issuer == peer.issuer else 0.0,
        "seniority": 1.0 if target.seniority == peer.seniority else 0.0,
        "instrument_structure": 1.0 if target.instrument_type == peer.instrument_type else 0.0,
    }
    return SimilarityResult(sum(contributions.values()) / len(contributions), contributions)
