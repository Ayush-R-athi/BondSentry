from __future__ import annotations

from dataclasses import dataclass

from bondsentry.decisions.abstention import Decision
from bondsentry.uncertainty.conformal import PredictionInterval
from bondsentry.uncertainty.health import EvidenceHealth, RetrospectiveCalibrationHealth


@dataclass(frozen=True)
class UnifiedValuationResult:
    valuation_id: str
    data_classification: str
    target_isin: str
    estimated_spread: float | None
    estimated_clean_price: float | None
    estimated_dirty_price: float | None
    fair_value: float | None
    spread_interval: PredictionInterval | None
    price_interval: tuple[float | None, float | None, str | None] | None
    eligible_peer_count: int
    effective_peer_count: float
    peer_sensitivity: dict
    calibration_status: str
    evidence_health: EvidenceHealth | None
    retrospective_health: RetrospectiveCalibrationHealth | None
    decision: Decision
    evidence: dict


def public_payload(result: UnifiedValuationResult) -> dict:
    """Safe API/dashboard payload: never expose diagnostic evidence candidates."""
    return {
        "valuation_id": result.valuation_id,
        "data_classification": result.data_classification,
        "target_isin": result.target_isin,
        "estimated_spread": result.estimated_spread,
        "estimated_clean_price": result.estimated_clean_price,
        "estimated_dirty_price": result.estimated_dirty_price,
        "fair_value": result.fair_value,
        "spread_interval": result.spread_interval,
        "price_interval": result.price_interval,
        "eligible_peer_count": result.eligible_peer_count,
        "effective_peer_count": result.effective_peer_count,
        "decision_status": result.decision.status.value,
        "decision_reasons": list(result.decision.reasons),
    }
