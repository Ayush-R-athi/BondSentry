from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import math

from .models import SyntheticPeer


@dataclass(frozen=True)
class WeightingPolicy:
    recency_tau_days: float = 14.0
    liquidity_reference: float = 10_000_000.0


@dataclass(frozen=True)
class PeerWeight:
    isin: str
    recency_weight: float
    liquidity_weight: float
    similarity_weight: float
    raw_weight: float
    normalized_weight: float


def calculate_weights(peers_and_scores: tuple[tuple[SyntheticPeer, float], ...], valuation_date: date, policy: WeightingPolicy) -> tuple[PeerWeight, ...]:
    if policy.recency_tau_days <= 0 or policy.liquidity_reference <= 0:
        raise ValueError("weighting policy parameters must be positive")
    raw: list[tuple[SyntheticPeer, float, float, float, float]] = []
    for peer, score in peers_and_scores:
        age = (valuation_date - peer.trade_date).days
        recency = math.exp(-max(age, 0) / policy.recency_tau_days)
        liquidity = min(1.0, math.log1p(max(peer.trade_value, 0.0)) / math.log1p(policy.liquidity_reference))
        similarity = max(0.0, min(1.0, score))
        raw.append((peer, recency, liquidity, similarity, recency * liquidity * similarity))
    total = sum(item[4] for item in raw)
    if total <= 0 or not math.isfinite(total):
        raise ValueError("ZERO_TOTAL_WEIGHT")
    return tuple(PeerWeight(peer.isin, recency, liquidity, similarity, value, value / total) for peer, recency, liquidity, similarity, value in raw)


def effective_peer_count(weights: tuple[PeerWeight, ...]) -> float:
    denominator = sum(weight.normalized_weight**2 for weight in weights)
    return 0.0 if denominator == 0 else 1.0 / denominator
