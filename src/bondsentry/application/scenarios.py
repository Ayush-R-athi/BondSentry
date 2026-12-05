from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date

from bondsentry.instruments.bond_terms import BondTerms
from bondsentry.synthetic_inference_demo import synthetic_target
from bondsentry.synthetic_peers import synthetic_peer_universe

from .valuation_service import CalibrationConfiguration, UnifiedConfiguration, run_unified_valuation


@dataclass(frozen=True)
class ScenarioResult:
    name: str
    result: object


def run_scenario_matrix() -> tuple[ScenarioResult, ...]:
    as_of, target, peers = date(2026, 6, 15), synthetic_target(), synthetic_peer_universe()
    fresh = tuple(replace(peer, trade_date=as_of) for peer in peers)
    dominant = tuple(replace(peer, trade_date=as_of, trade_value=(1_000_000_000.0 if i == 0 else 1.0), synthetic_credit_spread=(0.01 if i == 0 else 0.04)) for i, peer in enumerate(peers[:3]))
    invalid_target = replace(target, terms=replace(target.terms, annual_coupon_rate=None))
    return (
        ScenarioResult("A_RECENT_STABLE", run_unified_valuation(target, fresh, as_of)),
        ScenarioResult("B_STALE_EVIDENCE", run_unified_valuation(target, peers, as_of)),
        ScenarioResult("C_NO_ELIGIBLE_PEERS", run_unified_valuation(target, (), as_of)),
        ScenarioResult("D_INSUFFICIENT_CALIBRATION", run_unified_valuation(target, fresh, as_of, UnifiedConfiguration(calibration=CalibrationConfiguration(calibration_count=10, min_calibration_samples=100)))),
        ScenarioResult("E_DOMINANT_PEER", run_unified_valuation(target, dominant, as_of)),
        ScenarioResult("F_REGIME_SHIFT_MONITOR", run_unified_valuation(target, peers, as_of, UnifiedConfiguration(calibration=CalibrationConfiguration(evaluation_regime="shift")))),
        ScenarioResult("G_INVALID_TERMS", run_unified_valuation(invalid_target, peers, as_of)),
        ScenarioResult("H_INVALID_CURVE", run_unified_valuation(target, peers, as_of, UnifiedConfiguration(curve_valid=False))),
    )
