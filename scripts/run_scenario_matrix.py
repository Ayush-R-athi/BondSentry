"""Run deterministic synthetic scenario matrix; no incoming data is read."""
from __future__ import annotations

from bondsentry.application.scenarios import run_scenario_matrix


if __name__ == "__main__":
    print("SYNTHETIC SCENARIO MATRIX — NOT REAL MARKET VALUATION")
    for scenario in run_scenario_matrix():
        result = scenario.result
        interval = result.price_interval or (None, None, "NOT_AVAILABLE")
        health = result.evidence_health.status if result.evidence_health else "NOT_AVAILABLE"
        print(f"{scenario.name}: status={result.decision.status}; reasons={','.join(result.decision.reasons) or 'NONE'}; peers={result.eligible_peer_count}; price={result.estimated_dirty_price}; price_interval={interval}; evidence_health={health}; retrospective_health={result.retrospective_health.status if result.retrospective_health else 'NOT_AVAILABLE'}")
