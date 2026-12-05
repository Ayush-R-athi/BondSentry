from dataclasses import replace
from datetime import date, timedelta

import pytest

from bondsentry.instruments.bond_terms import Currency
from bondsentry.peers.eligibility import EligibilityPolicy, discover_peers
from bondsentry.peers.similarity import SimilarityPolicy, calculate_similarity
from bondsentry.peers.weighting import WeightingPolicy, calculate_weights, effective_peer_count
from bondsentry.synthetic_inference_demo import synthetic_target
from bondsentry.synthetic_peers import synthetic_peer_universe


def test_discovery_records_exclusions_and_keeps_identical_peer() -> None:
    target, peers, as_of = synthetic_target(), synthetic_peer_universe(), date(2026, 6, 15)
    assessed = discover_peers(target, peers, as_of, EligibilityPolicy())
    assert any(item.eligible for item in assessed)
    reasons = {reason for item in assessed for reason in item.reasons}
    assert {"RATING_MISMATCH", "SENIORITY_MISMATCH", "CURRENCY_MISMATCH", "INSTRUMENT_STRUCTURE_MISMATCH", "STALE_OBSERVATION", "MISSING_SYNTHETIC_SPREAD"}.issubset(reasons)


def test_similarity_and_weights_are_transparent_and_normalized() -> None:
    target, peers, as_of = synthetic_target(), synthetic_peer_universe(), date(2026, 6, 15)
    eligible = [item.peer for item in discover_peers(target, peers, as_of, EligibilityPolicy()) if item.eligible]
    scores = [calculate_similarity(target, peer, SimilarityPolicy()) for peer in eligible]
    assert all(0 <= item.score <= 1 and set(item.contributions) == {"maturity", "rating", "sector", "issuer", "seniority", "instrument_structure"} for item in scores)
    weights = calculate_weights(tuple(zip(eligible, [item.score for item in scores], strict=True)), as_of, WeightingPolicy())
    assert sum(item.normalized_weight for item in weights) == pytest.approx(1)
    assert effective_peer_count(weights) <= len(weights)


def test_old_observation_has_lower_recency_weight() -> None:
    peer = synthetic_peer_universe()[0]
    old = replace(peer, trade_date=date(2026, 5, 1))
    fresh_weights = calculate_weights(((peer, 1.0),), date(2026, 6, 15), WeightingPolicy(recency_tau_days=20))
    old_weights = calculate_weights(((old, 1.0),), date(2026, 6, 15), WeightingPolicy(recency_tau_days=20))
    assert old_weights[0].recency_weight < fresh_weights[0].recency_weight
