from fastapi.testclient import TestClient

from bondsentry.api.main import app


client = TestClient(app)


def test_health_and_data_summary_are_synthetic_only() -> None:
    assert client.get("/health").json()["status"] == "ok"
    summary = client.get("/v1/data/summary").json()
    assert summary["real_data_valuation"] == "BLOCKED"
    assert summary["restricted_data_exposed"] is False


def test_scenario_responses_and_public_abstention_redaction() -> None:
    approved = client.post("/v1/valuations", json={"scenario": "A_RECENT_STABLE"})
    warning = client.post("/v1/valuations", json={"scenario": "B_STALE_EVIDENCE"})
    abstain = client.post("/v1/valuations", json={"scenario": "D_INSUFFICIENT_CALIBRATION"})
    assert approved.status_code == warning.status_code == abstain.status_code == 200
    assert approved.json()["decision_status"] == "APPROVED"
    assert warning.json()["decision_status"] == "WARNING"
    public = abstain.json()
    assert public["decision_status"] == "ABSTAIN"
    assert public["fair_value"] is public["estimated_clean_price"] is public["estimated_dirty_price"] is None
    assert public["price_interval"] is None
    assert "diagnostic_candidate_not_for_use" not in public
    evidence = client.get(f"/v1/valuations/{public['valuation_id']}/evidence")
    assert evidence.status_code == 200
    assert "diagnostic_candidate_not_for_use" not in evidence.json()
    assert "data/incoming" not in evidence.text.lower()


def test_public_target_terms_and_actual_accrual_are_available_when_computed() -> None:
    response = client.post("/v1/valuations", json={"scenario": "A_RECENT_STABLE"})
    assert response.status_code == 200
    public = response.json()
    assert public["target_instrument"] == {
        "coupon_rate": 0.08,
        "maturity_date": "2030-06-15",
        "face_value": 1000,
        "coupon_frequency": "SEMIANNUAL",
        "day_count": "ACT/365F",
        "valuation_date": "2026-06-15",
    }
    assert public["accrued_interest"] == 0.0


def test_abstained_public_response_keeps_price_suppression_with_safe_terms() -> None:
    public = client.post("/v1/valuations", json={"scenario": "D_INSUFFICIENT_CALIBRATION"}).json()
    assert public["decision_status"] == "ABSTAIN"
    assert public["fair_value"] is public["estimated_clean_price"] is public["estimated_dirty_price"] is None
    assert public["price_interval"] is None
    assert public["accrued_interest"] == 0.0
    assert "diagnostic_candidate_not_for_use" not in public


def test_validation_scenarios_metrics_and_real_data_block() -> None:
    result = client.post("/v1/scenarios/run", json={"scenario": "H_INVALID_CURVE"})
    assert result.status_code == 200 and result.json()["decision_status"] == "ABSTAIN"
    assert client.get("/v1/scenarios").status_code == 200
    assert client.get("/v1/metrics").status_code == 200
    blocked = client.post("/v1/valuations", json={"is_synthetic": False})
    assert blocked.status_code == 422 and "REAL_DATA_VALUATION_BLOCKED" in blocked.text
    incomplete = client.post("/v1/valuations", json={"is_synthetic": True})
    assert incomplete.status_code == 422 and "MISSING_SYNTHETIC_CONTRACTUAL_TERMS" in incomplete.text
