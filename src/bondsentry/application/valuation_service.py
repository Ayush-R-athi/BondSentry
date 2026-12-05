from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
import uuid

from bondsentry.decisions.abstention import Decision, DecisionStatus, decide
from bondsentry.decisions.risk_policy import RiskPolicy
from bondsentry.evidence.audit_ledger import AuditLedger
from bondsentry.evidence.evidence_builder import configuration_hash
from bondsentry.instruments.bond_terms import InstrumentValidationError
from bondsentry.instruments.cashflows import accrued_interest
from bondsentry.instruments.schedules import generate_coupon_periods
from bondsentry.peers.models import ComparableTarget, SyntheticPeer
from bondsentry.synthetic import SYNTHETIC_NSS_PARAMETERS
from bondsentry.uncertainty.calibration import fit_from_episodes, price_interval
from bondsentry.uncertainty.conformal import ConformalPolicy
from bondsentry.uncertainty.diagnostics import evaluate
from bondsentry.uncertainty.health import inference_health, retrospective_health
from bondsentry.uncertainty.synthetic_data import generate_episodes
from bondsentry.valuation.engine import SyntheticInferenceConfig, _price, infer_synthetic_value
from bondsentry.valuation.estimators import estimate_spread

from .result_models import UnifiedValuationResult


@dataclass(frozen=True)
class CalibrationConfiguration:
    calibration_count: int = 200
    calibration_seed: int = 1701
    evaluation_count: int = 100
    evaluation_seed: int = 90210
    evaluation_regime: str = "stable"
    nominal_coverage: float = 0.90
    min_calibration_samples: int = 100


@dataclass(frozen=True)
class UnifiedConfiguration:
    inference: SyntheticInferenceConfig = SyntheticInferenceConfig()
    calibration: CalibrationConfiguration = CalibrationConfiguration()
    curve_valid: bool = True
    model_version: str = "unified-synthetic-v1"


def _public_target_terms(target: ComparableTarget, valuation_date: date) -> dict:
    """Safe contractual fields already present in the target input."""
    terms = target.terms
    return {
        "coupon_rate": terms.annual_coupon_rate,
        "maturity_date": terms.maturity_date.isoformat() if terms.maturity_date else None,
        "face_value": terms.face_value,
        "coupon_frequency": terms.coupon_frequency.value if terms.coupon_frequency else None,
        "day_count": terms.day_count.value if terms.day_count else None,
        "valuation_date": valuation_date.isoformat(),
    }


def _safe_accrued_interest(target: ComparableTarget, valuation_date: date) -> float | None:
    """Expose an actual accrual only when the contractual calculation is valid."""
    try:
        return accrued_interest(target.terms, generate_coupon_periods(target.terms), valuation_date)
    except (InstrumentValidationError, ValueError):
        return None


def _merge(base: Decision, current: Decision) -> Decision:
    if base.status is DecisionStatus.ABSTAIN or current.status is DecisionStatus.ABSTAIN:
        reasons = tuple(dict.fromkeys(base.reasons + current.reasons))
        return Decision(DecisionStatus.ABSTAIN, reasons)
    if base.status is DecisionStatus.WARNING or current.status is DecisionStatus.WARNING:
        return Decision(DecisionStatus.WARNING, tuple(dict.fromkeys(base.reasons + current.reasons)))
    return Decision(DecisionStatus.APPROVED, ())


def run_unified_valuation(target: ComparableTarget, peers: tuple[SyntheticPeer, ...], valuation_date: date, configuration: UnifiedConfiguration = UnifiedConfiguration(), ledger: AuditLedger | None = None) -> UnifiedValuationResult:
    full_config_hash = configuration_hash(asdict(configuration))
    valuation_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{target.terms.isin}|{valuation_date.isoformat()}|{full_config_hash}"))
    public_terms = _public_target_terms(target, valuation_date)
    actual_accrued_interest = _safe_accrued_interest(target, valuation_date)
    if not configuration.curve_valid:
        decision = Decision(DecisionStatus.ABSTAIN, ("INVALID_CURVE",))
        evidence = {"valuation_id": valuation_id, "valuation_data_classification": "SYNTHETIC", "is_synthetic": True, "configuration_hash": full_config_hash, "decision_status": decision.status.value, "decision_reasons": list(decision.reasons), "model_version": configuration.model_version, "target_instrument": public_terms, "accrued_interest": actual_accrued_interest}
        if ledger: ledger.append(evidence)
        return UnifiedValuationResult(valuation_id, "SYNTHETIC", target.terms.isin, None, None, None, None, None, None, 0, 0.0, {}, "NOT_RUN", None, None, decision, evidence)
    inference = infer_synthetic_value(target, peers, valuation_date, configuration.inference)
    if inference.estimated_spread is None or inference.final_price is None:
        evidence = {**inference.evidence, "valuation_id": valuation_id, "configuration_hash": full_config_hash, "model_version": configuration.model_version, "target_instrument": public_terms, "accrued_interest": actual_accrued_interest}
        if ledger: ledger.append(evidence)
        return UnifiedValuationResult(valuation_id, "SYNTHETIC", target.terms.isin, None, None, None, None, None, None, len(inference.evidence["selected_peers"]), inference.evidence["effective_peer_count"], inference.evidence["peer_sensitivity"], "NOT_RUN", None, None, inference.decision, evidence)
    cal_cfg = configuration.calibration
    calibration_rows = generate_episodes(cal_cfg.calibration_count, cal_cfg.calibration_seed, "stable")
    calibration = fit_from_episodes(calibration_rows, cal_cfg.nominal_coverage, "synthetic-calibration-v1", ConformalPolicy(cal_cfg.min_calibration_samples))
    interval = calibration.interval(inference.estimated_spread)
    prices = price_interval(interval, lambda spread: _price(target, spread, valuation_date))
    evaluation = evaluate(generate_episodes(cal_cfg.evaluation_count, cal_cfg.evaluation_seed, cal_cfg.evaluation_regime), calibration)
    selected_isins = {peer["isin"] for peer in inference.evidence["selected_peers"]}
    selected = [peer for peer in peers if peer.isin in selected_isins]
    weights = {item["isin"]: item["normalized_weight"] for item in inference.evidence["weights"]}
    values = tuple((peer.isin, peer.synthetic_credit_spread, weights[peer.isin]) for peer in selected if peer.synthetic_credit_spread is not None)
    dispersion = estimate_spread(values).weighted_absolute_deviation if values else 0.0
    age = max((valuation_date - peer.trade_date).days for peer in selected) if selected else 0
    min_similarity = min((peer["similarity"] for peer in inference.evidence["selected_peers"]), default=0.0)
    low, high, failed = prices
    relative_width = (high - low) / inference.final_price if low is not None and high is not None else None
    evidence_health = inference_health(peer_age_days=age, effective_peer_count=inference.evidence["effective_peer_count"], dispersion=dispersion, minimum_similarity=min_similarity, relative_peer_sensitivity=inference.evidence["peer_sensitivity"].get("relative_price_sensitivity") or 0.0, relative_interval_width=relative_width)
    retrospective = retrospective_health(evaluation)  # Metadata only: not used in this valuation's decision.
    current = decide(eligible_count=len(selected), effective_count=inference.evidence["effective_peer_count"], max_age_days=age, dispersion=dispersion, relative_price_sensitivity=inference.evidence["peer_sensitivity"].get("relative_price_sensitivity") or 0.0, price=inference.final_price, policy=RiskPolicy(), calibration_available=calibration.valid, interval_valid=failed is None, relative_interval_width=relative_width)
    decision = _merge(inference.decision, current)
    periods = generate_coupon_periods(target.terms)
    clean = inference.final_price - accrued_interest(target.terms, periods, valuation_date)
    evidence = {**inference.evidence, "valuation_id": valuation_id, "configuration_hash": full_config_hash, "model_version": configuration.model_version, "calibration": {"version": calibration.dataset_version, "valid": calibration.valid, "quantile": calibration.quantile, "sample_count": len(calibration.residuals), "nominal_coverage": calibration.nominal_coverage}, "prediction_interval": asdict(interval), "price_interval": {"lower": low, "upper": high, "failure": failed}, "inference_health": asdict(evidence_health), "retrospective_calibration_health": asdict(retrospective), "decision_status": decision.status.value, "decision_reasons": list(decision.reasons), "target_instrument": public_terms, "accrued_interest": actual_accrued_interest}
    public_clean, public_dirty, public_fair_value, public_prices = clean, inference.final_price, inference.final_price, prices
    if decision.status is DecisionStatus.ABSTAIN:
        evidence["diagnostic_candidate_not_for_use"] = {
            "estimated_clean_price": clean,
            "estimated_dirty_price": inference.final_price,
            "fair_value": inference.final_price,
            "price_interval": {"lower": low, "upper": high, "failure": failed},
        }
        # Redact candidate prices from the application-facing evidence structure.
        evidence["final_price"] = None
        evidence["price_interval"] = {"lower": None, "upper": None, "failure": "ABSTAINED_NOT_FOR_USE"}
        public_clean = public_dirty = public_fair_value = None
        public_prices = None
    if ledger: ledger.append(evidence)
    return UnifiedValuationResult(valuation_id, "SYNTHETIC", target.terms.isin, inference.estimated_spread, public_clean, public_dirty, public_fair_value, interval, public_prices, len(selected), inference.evidence["effective_peer_count"], inference.evidence["peer_sensitivity"], "AVAILABLE" if calibration.valid else "UNAVAILABLE", evidence_health, retrospective, decision, evidence)
