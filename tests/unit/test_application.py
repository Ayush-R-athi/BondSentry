from datetime import date

from bondsentry.application.pipeline import run_default_pipeline
from bondsentry.application.result_models import public_payload
from bondsentry.application.scenarios import run_scenario_matrix
from bondsentry.application.valuation_service import UnifiedConfiguration, run_unified_valuation
from bondsentry.curves.rates import basis_points_to_decimal, decimal_to_basis_points
from bondsentry.decisions.abstention import DecisionStatus
from bondsentry.evidence.audit_ledger import AuditLedger
from bondsentry.synthetic_inference_demo import synthetic_target
from bondsentry.synthetic_peers import synthetic_peer_universe


def test_rate_units_and_basis_points_are_explicit() -> None:
    assert basis_points_to_decimal(1) == 0.0001
    assert decimal_to_basis_points(0.0001) == 1


def test_unified_pipeline_deterministic_and_synthetic(tmp_path) -> None:
    first, second = run_default_pipeline(), run_default_pipeline()
    assert first.evidence == second.evidence
    assert first.data_classification == "SYNTHETIC"
    ledger_path = tmp_path / "unified.jsonl"
    run_unified_valuation(synthetic_target(), synthetic_peer_universe(), date(2026, 6, 15), ledger=AuditLedger(ledger_path))
    assert len(ledger_path.read_text(encoding="utf-8").splitlines()) == 1


def test_scenario_statuses_and_priority() -> None:
    outcomes = {item.name: item.result for item in run_scenario_matrix()}
    assert outcomes["A_RECENT_STABLE"].decision.status is DecisionStatus.APPROVED
    assert outcomes["B_STALE_EVIDENCE"].decision.status is DecisionStatus.WARNING
    assert outcomes["C_NO_ELIGIBLE_PEERS"].decision.status is DecisionStatus.ABSTAIN
    assert outcomes["D_INSUFFICIENT_CALIBRATION"].decision.status is DecisionStatus.ABSTAIN
    assert outcomes["G_INVALID_TERMS"].decision.status is DecisionStatus.ABSTAIN
    assert outcomes["H_INVALID_CURVE"].decision.status is DecisionStatus.ABSTAIN
    assert outcomes["F_REGIME_SHIFT_MONITOR"].retrospective_health.status.value == "SEVERE"


def test_abstain_redacts_public_price_outputs_but_labels_private_candidate() -> None:
    outcomes = {item.name: item.result for item in run_scenario_matrix()}
    abstained = outcomes["D_INSUFFICIENT_CALIBRATION"]
    assert abstained.decision.status is DecisionStatus.ABSTAIN
    assert abstained.estimated_clean_price is None
    assert abstained.estimated_dirty_price is None
    assert abstained.fair_value is None
    assert abstained.price_interval is None
    candidate = abstained.evidence["diagnostic_candidate_not_for_use"]
    assert candidate["fair_value"] > 0
    assert abstained.evidence["price_interval"]["failure"] == "ABSTAINED_NOT_FOR_USE"
    payload = public_payload(abstained)
    assert payload["fair_value"] is None
    assert "diagnostic_candidate_not_for_use" not in payload


def test_approved_and_warning_price_outputs_remain_available() -> None:
    outcomes = {item.name: item.result for item in run_scenario_matrix()}
    for name in ("A_RECENT_STABLE", "B_STALE_EVIDENCE"):
        result = outcomes[name]
        assert result.decision.status is not DecisionStatus.ABSTAIN
        assert result.estimated_clean_price is not None
        assert result.estimated_dirty_price is not None
        assert result.fair_value == result.estimated_dirty_price
        assert result.price_interval is not None
