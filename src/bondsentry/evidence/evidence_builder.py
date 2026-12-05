from __future__ import annotations

import hashlib
import json
from datetime import date


def configuration_hash(configuration: object) -> str:
    return hashlib.sha256(json.dumps(configuration, sort_keys=True, default=str, separators=(",", ":")).encode()).hexdigest()


def build_evidence(*, valuation_id: str, target_isin: str, valuation_date: date, selected: list[dict], rejected: list[dict], weights: list[dict], estimated_spread: float | None, effective_peer_count: float, final_price: float | None, decision: str, reasons: tuple[str, ...], sensitivity: dict, config_hash: str) -> dict:
    return {"valuation_id": valuation_id, "valuation_data_classification": "SYNTHETIC", "is_synthetic": True, "target_isin": target_isin, "valuation_date": valuation_date.isoformat(), "selected_peers": selected, "rejected_peers": rejected, "weights": weights, "estimated_spread": estimated_spread, "effective_peer_count": effective_peer_count, "final_price": final_price, "decision_status": decision, "decision_reasons": list(reasons), "peer_sensitivity": sensitivity, "curve_version": "synthetic-nss-v1", "model_version": "synthetic-peer-v1", "configuration_hash": config_hash}
