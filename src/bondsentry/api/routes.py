from __future__ import annotations

from dataclasses import asdict, replace
from datetime import date

from fastapi import APIRouter, HTTPException, status
from fastapi.encoders import jsonable_encoder

from bondsentry.application.result_models import public_payload
from bondsentry.application.scenarios import run_scenario_matrix
from bondsentry.application.valuation_service import run_unified_valuation
from bondsentry.instruments.bond_terms import CouponFrequency, DayCountConvention, PriceBasis
from bondsentry.synthetic_inference_demo import synthetic_target
from bondsentry.synthetic_peers import synthetic_peer_universe
from bondsentry.uncertainty.pipeline import run_synthetic_experiment

from .schemas import ScenarioRequest, ValuationRequest

router = APIRouter()
_results: dict[str, object] = {}


def _safe_evidence(result) -> dict:
    evidence = dict(result.evidence)
    evidence.pop("diagnostic_candidate_not_for_use", None)
    return evidence


def _response(result) -> dict:
    payload = public_payload(result)
    payload.update({"calibration_status": result.calibration_status, "peer_sensitivity": result.peer_sensitivity, "evidence_health": asdict(result.evidence_health) if result.evidence_health else None, "retrospective_health": asdict(result.retrospective_health) if result.retrospective_health else None, "model_version": result.evidence.get("model_version"), "configuration_version": result.evidence.get("configuration_hash"), "audit_reference": result.valuation_id, "target_instrument": result.evidence.get("target_instrument"), "accrued_interest": result.evidence.get("accrued_interest")})
    return jsonable_encoder(payload)


def _store(result) -> dict:
    _results[result.valuation_id] = result
    return _response(result)


@router.get("/health")
def health():
    return {"status": "ok", "data_classification": "SYNTHETIC_ONLY", "real_data_valuation": "BLOCKED"}


@router.get("/v1/data/summary")
def data_summary():
    return {"data_classification": "SYNTHETIC_ONLY", "peer_universe_size": len(synthetic_peer_universe()), "real_data_valuation": "BLOCKED", "restricted_data_exposed": False}


@router.post("/v1/valuations")
def create_valuation(request: ValuationRequest):
    if request.scenario:
        outcomes = {item.name: item.result for item in run_scenario_matrix()}
        if request.scenario not in outcomes:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail={"code": "SCENARIO_NOT_FOUND"})
        return _store(outcomes[request.scenario])
    base = synthetic_target()
    terms = replace(base.terms, isin=request.isin or base.terms.isin, annual_coupon_rate=request.coupon_rate, face_value=request.face_value, maturity_date=request.maturity_date, coupon_frequency=CouponFrequency(request.coupon_frequency), day_count=DayCountConvention(request.day_count), price_basis=PriceBasis(request.price_basis), settlement_date=request.valuation_date)
    target = replace(base, terms=terms)
    return _store(run_unified_valuation(target, synthetic_peer_universe(), request.valuation_date))


@router.get("/v1/valuations/{valuation_id}")
def get_valuation(valuation_id: str):
    result = _results.get(valuation_id)
    if result is None: raise HTTPException(status.HTTP_404_NOT_FOUND, detail={"code": "VALUATION_NOT_FOUND"})
    return _response(result)


@router.get("/v1/valuations/{valuation_id}/evidence")
def get_evidence(valuation_id: str):
    result = _results.get(valuation_id)
    if result is None: raise HTTPException(status.HTTP_404_NOT_FOUND, detail={"code": "VALUATION_NOT_FOUND"})
    return jsonable_encoder(_safe_evidence(result))


@router.get("/v1/metrics")
def metrics():
    experiment = run_synthetic_experiment()
    return jsonable_encoder({"data_classification": "SYNTHETIC", "calibration": {str(key): asdict(value) for key, value in experiment.metrics.items()}, "regime_metrics": {key: asdict(value) for key, value in experiment.regime_metrics.items()}})


@router.get("/v1/scenarios")
def scenarios():
    return {"scenarios": [item.name for item in run_scenario_matrix()]}


@router.post("/v1/scenarios/run")
def run_scenario(request: ScenarioRequest):
    return create_valuation(ValuationRequest(scenario=request.scenario))
