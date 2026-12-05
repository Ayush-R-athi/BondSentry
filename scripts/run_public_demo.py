"""Run the complete public, synthetic-only BondSentry demonstration.

This runner deliberately reads only committed fixtures in ``data/sample``.  It
does not read ``data/incoming`` or any restricted CCIL-derived output.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from time import perf_counter

from bondsentry.application.pipeline import run_default_pipeline
from bondsentry.application.result_models import public_payload
from bondsentry.curves.nss import nss_spot_rate


ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DIR = ROOT / "data" / "sample"
REPORT_DIR = ROOT / "reports" / "public"


def load_public_fixtures() -> tuple[dict[str, object], list[dict[str, str]]]:
    """Load and validate the small, distributable synthetic fixtures."""
    parameters = json.loads((SAMPLE_DIR / "synthetic_nss_parameters.json").read_text(encoding="utf-8"))
    with (SAMPLE_DIR / "synthetic_trades.csv").open(newline="", encoding="utf-8") as handle:
        trades = list(csv.DictReader(handle))
    required_parameters = {"beta0", "beta1", "beta2", "beta3", "tau1", "tau2", "is_synthetic"}
    required_trade_columns = {"ISIN", "Trade Date", "Weighted Average Price (Rs.)", "is_synthetic"}
    if not required_parameters <= parameters.keys() or parameters.get("is_synthetic") is not True:
        raise ValueError("INVALID_SYNTHETIC_CURVE_FIXTURE")
    if not trades or not required_trade_columns <= trades[0].keys() or any(row.get("is_synthetic", "").lower() != "true" for row in trades):
        raise ValueError("INVALID_SYNTHETIC_TRADE_FIXTURE")
    return parameters, trades


def safe_evidence(evidence: dict) -> dict:
    """Keep the generated demonstration report aligned with public safety."""
    return {key: value for key, value in evidence.items() if key != "diagnostic_candidate_not_for_use"}


def main() -> None:
    started = perf_counter()
    parameters, trades = load_public_fixtures()
    curve_parameters = {key: value for key, value in parameters.items() if key.startswith(("beta", "tau"))}
    curve_points = nss_spot_rate([0.0, 1.0, 5.0, 10.0], **curve_parameters).tolist()
    result = run_default_pipeline()
    payload = public_payload(result)
    report = {
        "data_classification": "SYNTHETIC_ONLY",
        "disclaimer": "SYNTHETIC DEMONSTRATION — NOT REAL MARKET VALUATION.",
        "fixture_validation": {"curve_fixture": "valid", "synthetic_trade_rows": len(trades)},
        "reconstructed_nss_spot_rates_decimal": curve_points,
        "public_valuation": payload,
        "evidence": safe_evidence(result.evidence),
        "duration_seconds": perf_counter() - started,
    }
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "public_demo_evidence_report.json").write_text(json.dumps(report, default=str, indent=2, sort_keys=True), encoding="utf-8")
    summary = [
        "# Public synthetic demonstration evidence report",
        "",
        "**SYNTHETIC DEMONSTRATION — NOT REAL MARKET VALUATION.**",
        "",
        f"- Synthetic trade fixtures validated: {len(trades)}",
        f"- Decision: {result.decision.status.value}",
        f"- Eligible peers: {result.eligible_peer_count}",
        f"- Effective peer count: {result.effective_peer_count:.3f}",
        f"- Duration: {report['duration_seconds']:.3f} seconds",
        "- Full public-safe evidence: `reports/public/public_demo_evidence_report.json`.",
    ]
    (REPORT_DIR / "public_demo_evidence_report.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print(json.dumps({"decision": result.decision.status.value, "duration_seconds": report["duration_seconds"], "report": "reports/public/public_demo_evidence_report.json"}, indent=2))


if __name__ == "__main__":
    main()
