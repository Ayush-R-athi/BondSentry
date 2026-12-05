"""Generate reproducible synthetic software benchmarks for BondSentry."""
from __future__ import annotations

import importlib.metadata
import os
import platform
import statistics
import tracemalloc
from datetime import date
from pathlib import Path
from time import perf_counter_ns

from fastapi.testclient import TestClient

from bondsentry.api.main import app
from bondsentry.application.pipeline import run_default_pipeline
from bondsentry.curves.nss import nss_spot_rate
from bondsentry.evidence.influence import leave_one_out
from bondsentry.instruments.cashflows import generate_cashflows
from bondsentry.instruments.schedules import generate_coupon_periods
from bondsentry.peers.eligibility import EligibilityPolicy, discover_peers
from bondsentry.peers.similarity import SimilarityPolicy, calculate_similarity
from bondsentry.peers.weighting import WeightingPolicy, calculate_weights
from bondsentry.synthetic import SYNTHETIC_NSS_PARAMETERS
from bondsentry.synthetic_inference_demo import synthetic_target
from bondsentry.synthetic_peers import synthetic_peer_universe
from bondsentry.uncertainty.calibration import fit_from_episodes
from bondsentry.uncertainty.conformal import ConformalPolicy
from bondsentry.uncertainty.synthetic_data import generate_episodes
from bondsentry.valuation.engine import _price
from bondsentry.valuation.estimators import estimate_spread


ROOT = Path(__file__).resolve().parents[1]
WARMUPS = 5
ITERATIONS = 30


def sample(name: str, operation) -> dict[str, float | int | str]:
    for _ in range(WARMUPS):
        operation()
    tracemalloc.start()
    elapsed = []
    for _ in range(ITERATIONS):
        started = perf_counter_ns()
        operation()
        elapsed.append((perf_counter_ns() - started) / 1_000_000)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    ordered = sorted(elapsed)
    return {
        "name": name,
        "p50_ms": statistics.median(ordered),
        "p95_ms": ordered[round((len(ordered) - 1) * 0.95)],
        "p99_ms": ordered[round((len(ordered) - 1) * 0.99)],
        "throughput_per_second": 1000 / statistics.mean(ordered),
        "python_peak_allocation_kib": peak / 1024,
    }


def system_ram_gib() -> float | None:
    if os.name != "nt":
        return None
    import ctypes

    class MemoryStatus(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("memory_load", ctypes.c_ulong), ("total_phys", ctypes.c_ulonglong), ("avail_phys", ctypes.c_ulonglong), ("total_page_file", ctypes.c_ulonglong), ("avail_page_file", ctypes.c_ulonglong), ("total_virtual", ctypes.c_ulonglong), ("avail_virtual", ctypes.c_ulonglong), ("avail_extended_virtual", ctypes.c_ulonglong)]

    status = MemoryStatus()
    status.length = ctypes.sizeof(status)
    return status.total_phys / 1024**3 if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)) else None


def main() -> None:
    target, peers, valuation_date = synthetic_target(), synthetic_peer_universe(), date(2026, 6, 15)
    assessments = discover_peers(target, peers, valuation_date, EligibilityPolicy())
    eligible = tuple(item.peer for item in assessments if item.eligible)
    weights = calculate_weights(tuple((peer, calculate_similarity(target, peer, SimilarityPolicy()).score) for peer in eligible), valuation_date, WeightingPolicy())
    weight_map = {row.isin: row.normalized_weight for row in weights}
    values = tuple((peer.isin, peer.synthetic_credit_spread, weight_map[peer.isin]) for peer in eligible if peer.synthetic_credit_spread is not None)
    estimate = estimate_spread(values)
    price = _price(target, estimate.weighted_median, valuation_date)
    calibration = fit_from_episodes(generate_episodes(200, 1701), 0.9, "synthetic-benchmark-v1", ConformalPolicy(100))
    client = TestClient(app)
    curve_parameters = {key: value for key, value in SYNTHETIC_NSS_PARAMETERS.items() if key != "is_synthetic"}
    rows = [
        sample("NSS curve evaluation", lambda: nss_spot_rate([0.0, 0.25, 1.0, 5.0, 10.0], **curve_parameters)),
        sample("Bond cash-flow generation", lambda: generate_cashflows(target.terms, generate_coupon_periods(target.terms))),
        sample("Comparable peer discovery", lambda: discover_peers(target, peers, valuation_date, EligibilityPolicy())),
        sample("Weighted spread estimation", lambda: estimate_spread(values)),
        sample("Leave-one-peer-out sensitivity", lambda: leave_one_out(values, estimate.weighted_median, price, lambda spread: _price(target, spread, valuation_date))),
        sample("Conformal interval calculation", lambda: calibration.interval(estimate.weighted_median)),
        sample("Full synthetic valuation pipeline", run_default_pipeline),
        sample("API health request (in-process ASGI)", lambda: client.get("/health").raise_for_status()),
    ]
    versions = {package: importlib.metadata.version(package) for package in ("duckdb", "fastapi", "numpy", "pandas", "plotly", "scipy", "streamlit")}
    system = {"operating_system": platform.platform(), "python": platform.python_version(), "cpu_logical_count": os.cpu_count(), "ram_gib": system_ram_gib(), "dependency_versions": versions, "synthetic_peer_universe": len(peers), "synthetic_trade_fixture_rows": 2}
    output = ["# Synthetic software performance benchmarks", "", "**SYNTHETIC SOFTWARE PERFORMANCE BENCHMARKS.** These measure local software execution, not real-market valuation accuracy or prediction performance.", "", f"- Warm-up iterations: {WARMUPS}", f"- Measured iterations per operation: {ITERATIONS}", f"- System: `{system['operating_system']}`", f"- Python: `{system['python']}`", f"- Logical CPU count: `{system['cpu_logical_count']}`", f"- RAM: `{system['ram_gib']:.2f} GiB`" if system["ram_gib"] is not None else "- RAM: not reliably measurable on this platform", f"- Synthetic peers: {len(peers)}; synthetic trade-fixture rows: 2", "- Peak memory is Python allocation peak from `tracemalloc`, not process RSS.", "", "| Operation | p50 ms | p95 ms | p99 ms | Throughput/s | Python peak KiB |", "|---|---:|---:|---:|---:|---:|"]
    output.extend(f"| {row['name']} | {row['p50_ms']:.3f} | {row['p95_ms']:.3f} | {row['p99_ms']:.3f} | {row['throughput_per_second']:.1f} | {row['python_peak_allocation_kib']:.1f} |" for row in rows)
    output.extend(["", "## Dependencies", "", *[f"- `{name}`: `{version}`" for name, version in versions.items()], "", "API latency uses FastAPI's in-process ASGI test client. It does not include TCP/network latency."])
    destination = ROOT / "reports" / "public" / "benchmark_results.md"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(output) + "\n", encoding="utf-8")
    print(destination.relative_to(ROOT))


if __name__ == "__main__":
    main()
