from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date
import math
import uuid

from bondsentry.curves.discounting import Compounding, FlatCurve, RateUnit
from bondsentry.curves.nss import nss_spot_rate
from bondsentry.decisions.abstention import Decision, DecisionStatus, decide
from bondsentry.decisions.risk_policy import RiskPolicy
from bondsentry.evidence.audit_ledger import AuditLedger
from bondsentry.evidence.evidence_builder import build_evidence, configuration_hash
from bondsentry.evidence.influence import leave_one_out
from bondsentry.instruments.bond_terms import InstrumentValidationError
from bondsentry.instruments.cashflows import generate_cashflows
from bondsentry.instruments.schedules import generate_coupon_periods
from bondsentry.peers.eligibility import EligibilityPolicy, discover_peers
from bondsentry.peers.models import ComparableTarget, SyntheticPeer
from bondsentry.peers.similarity import SimilarityPolicy, calculate_similarity
from bondsentry.peers.weighting import WeightingPolicy, calculate_weights, effective_peer_count
from bondsentry.synthetic import SYNTHETIC_NSS_PARAMETERS
from .estimators import estimate_spread


@dataclass(frozen=True)
class SyntheticInferenceConfig:
    eligibility: EligibilityPolicy = EligibilityPolicy()
    similarity: SimilarityPolicy = SimilarityPolicy()
    weighting: WeightingPolicy = WeightingPolicy()
    risk: RiskPolicy = RiskPolicy()
    synthetic_spread_adjustment: float = 0.0


@dataclass(frozen=True)
class InferenceResult:
    valuation_data_classification: str
    estimated_spread: float | None
    final_price: float | None
    decision: Decision
    evidence: dict


def _price(target: ComparableTarget, spread: float, valuation_date: date) -> float:
    periods = generate_coupon_periods(target.terms)
    flows = generate_cashflows(target.terms, periods)
    parameters = {key: value for key, value in SYNTHETIC_NSS_PARAMETERS.items() if key != "is_synthetic"}
    total = 0.0
    for flow in flows:
        if flow.payment_date <= valuation_date:
            continue
        maturity = (flow.payment_date - valuation_date).days / 365.0
        rate = nss_spot_rate(maturity, **parameters) + spread
        curve = FlatCurve(rate, RateUnit.DECIMAL, Compounding.ANNUAL_EFFECTIVE, valuation_date, max_maturity=100)
        total += flow.amount * curve.discount_factor(maturity, valuation_date)
    if not math.isfinite(total) or total <= 0:
        raise ValueError("INVALID_NUMERICAL_RESULT")
    return total


def infer_synthetic_value(target: ComparableTarget, peers: tuple[SyntheticPeer, ...], valuation_date: date, config: SyntheticInferenceConfig = SyntheticInferenceConfig(), ledger: AuditLedger | None = None) -> InferenceResult:
    config_hash = configuration_hash(asdict(config))
    valuation_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{target.terms.isin}|{valuation_date.isoformat()}|{config_hash}"))
    rejected: list[dict] = []
    try:
        target.terms.validate_supported()
        assessments = discover_peers(target, peers, valuation_date, config.eligibility)
        eligible = [item.peer for item in assessments if item.eligible]
        rejected = [{"isin": item.peer.isin, "reasons": list(item.reasons)} for item in assessments if not item.eligible]
        if not eligible:
            raise ValueError("NO_ELIGIBLE_PEERS")
        scores = {peer.isin: calculate_similarity(target, peer, config.similarity) for peer in eligible}
        weights = calculate_weights(tuple((peer, scores[peer.isin].score) for peer in eligible), valuation_date, config.weighting)
        by_isin = {weight.isin: weight for weight in weights}
        values = tuple((peer.isin, peer.synthetic_credit_spread + config.synthetic_spread_adjustment, by_isin[peer.isin].normalized_weight) for peer in eligible if peer.synthetic_credit_spread is not None)
        estimate = estimate_spread(values)
        price = _price(target, estimate.weighted_median, valuation_date)
        influence = leave_one_out(values, estimate.weighted_median, price, lambda spread: _price(target, spread, valuation_date))
        max_price_impact = max((row.price_sensitivity for row in influence), default=float("inf"))
        sensitivity = {"most_influential_peer": max(influence, key=lambda row: row.price_sensitivity).isin if influence else None, "max_spread_sensitivity_bps": max((row.spread_sensitivity * 10_000 for row in influence), default=float("inf")), "max_price_sensitivity": max_price_impact, "relative_price_sensitivity": max_price_impact / price if price else float("inf"), "leave_one_out": [asdict(row) for row in influence]}
        age = max((valuation_date - peer.trade_date).days for peer in eligible) if eligible else 0
        decision = decide(eligible_count=len(eligible), effective_count=effective_peer_count(weights), max_age_days=age, dispersion=estimate.weighted_absolute_deviation, relative_price_sensitivity=sensitivity["relative_price_sensitivity"], price=price, policy=config.risk)
        selected = [{"isin": peer.isin, "issuer": peer.issuer, "maturity_date": peer.maturity_date.isoformat(), "rating": peer.rating, "trade_date": peer.trade_date.isoformat(), "observed_yield": peer.observed_yield, "observed_price": peer.observed_price, "trade_value": peer.trade_value, "similarity": scores[peer.isin].score, "contributions": scores[peer.isin].contributions, "synthetic_spread": peer.synthetic_credit_spread} for peer in eligible]
        weight_records = [asdict(weight) for weight in weights]
    except (InstrumentValidationError, ValueError) as error:
        code = error.code.value if isinstance(error, InstrumentValidationError) else str(error)
        decision, price, values, selected, weight_records, sensitivity = Decision(DecisionStatus.ABSTAIN, (code,)), None, (), [], [], {"most_influential_peer": None, "max_spread_sensitivity_bps": None, "max_price_sensitivity": None, "relative_price_sensitivity": None, "leave_one_out": []}
        estimate = None
    evidence = build_evidence(valuation_id=valuation_id, target_isin=target.terms.isin, valuation_date=valuation_date, selected=selected, rejected=rejected, weights=weight_records, estimated_spread=estimate.weighted_median if estimate else None, effective_peer_count=effective_peer_count(tuple()) if not weight_records else sum(weight["normalized_weight"]**2 for weight in weight_records) ** -1, final_price=price, decision=decision.status.value, reasons=decision.reasons, sensitivity=sensitivity, config_hash=config_hash)
    if ledger: ledger.append(evidence)
    return InferenceResult("SYNTHETIC", estimate.weighted_median if estimate else None, price, decision, evidence)
