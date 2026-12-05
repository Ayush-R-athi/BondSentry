from dataclasses import replace
from datetime import date

import pytest

from bondsentry.decisions.abstention import DecisionStatus
from bondsentry.evidence.audit_ledger import AuditLedger
from bondsentry.evidence.influence import leave_one_out
from bondsentry.synthetic_inference_demo import synthetic_target
from bondsentry.synthetic_peers import synthetic_peer_universe
from bondsentry.valuation.engine import SyntheticInferenceConfig, infer_synthetic_value
from bondsentry.valuation.estimators import estimate_spread, weighted_median


def test_weighted_median_is_robust_to_extreme_outlier() -> None:
    assert weighted_median(((0.01, 0.3), (0.02, 0.5), (1.00, 0.2))) == 0.02
    result = estimate_spread((("a", 0.01, 0.3), ("b", 0.02, 0.5), ("outlier", 1.00, 0.2)))
    assert result.weighted_median == 0.02
    assert result.weighted_mean > result.weighted_median
    assert "outlier" in result.outlier_isins


def test_zero_weight_and_no_peer_abstain() -> None:
    with pytest.raises(ValueError, match="ZERO_TOTAL_WEIGHT"):
        weighted_median(((0.01, 0.0),))
    result = infer_synthetic_value(synthetic_target(), (), date(2026, 6, 15))
    assert result.decision.status is DecisionStatus.ABSTAIN
    assert "NO_ELIGIBLE_PEERS" in result.decision.reasons
    assert result.final_price is None


def test_dominant_peer_has_detectable_influence() -> None:
    values = (("dominant", 0.01, 0.9), ("other", 0.04, 0.1))
    rows = leave_one_out(values, 0.01, 100.0, lambda spread: 100 - spread * 1000)
    dominant = next(row for row in rows if row.isin == "dominant")
    assert dominant.spread_sensitivity > 0.02
    assert dominant.price_sensitivity > 20


def test_engine_is_reproducible_and_ledger_is_append_only(tmp_path) -> None:
    target, peers, as_of = synthetic_target(), synthetic_peer_universe(), date(2026, 6, 15)
    ledger_path = tmp_path / "ledger.jsonl"
    ledger = AuditLedger(ledger_path)
    first = infer_synthetic_value(target, peers, as_of, ledger=ledger)
    second = infer_synthetic_value(target, peers, as_of, ledger=ledger)
    assert first.evidence == second.evidence
    assert first.valuation_data_classification == "SYNTHETIC"
    assert first.evidence["is_synthetic"] is True
    assert len(ledger_path.read_text(encoding="utf-8").splitlines()) == 2
    changed = infer_synthetic_value(target, peers, as_of, SyntheticInferenceConfig(synthetic_spread_adjustment=0.001))
    assert changed.evidence["configuration_hash"] != first.evidence["configuration_hash"]
