# Final verification — Phase H

**SYNTHETIC SOFTWARE VERIFICATION. This report does not claim real-market valuation accuracy.**

## Regression tests

- Command: `.\.venv\Scripts\python.exe -m pytest`
- Result: **45 passed, 0 failed, 0 skipped** in 3.36 seconds.
- Python: 3.12.4.
- A locked-environment import check succeeded for BondSentry, DuckDB, FastAPI, NumPy, Pandas, Plotly, SciPy, and Streamlit.

## One-command public demo

- Command: `uv run --locked python scripts/run_public_demo.py`
- Result: completed successfully in **0.042 seconds**.
- Output: `reports/public/public_demo_evidence_report.json` and `.md`.
- Scope: validates only `data/sample/`, reconstructs synthetic NSS points, and executes peer discovery, spread estimation, cash-flow pricing, conformal uncertainty, stability analysis, decisioning, and public-safe evidence reporting.

## Benchmarks

`scripts/run_benchmark.py` completed with 5 warm-up and 30 measured iterations per operation. Actual p50/p95/p99 latency, throughput, Python allocation peak, system details, and dependency versions are in [benchmark_results.md](benchmark_results.md). These are local synthetic software-performance measurements; they are not market prediction or valuation-accuracy metrics.

## API and dashboard

- FastAPI health: `ok`.
- Streamlit agent API: available; application status: `ready`; no rendered exception.
- `A_RECENT_STABLE`: APPROVED, public price and interval available.
- `B_STALE_EVIDENCE`, `E_DOMINANT_PEER`, and `F_REGIME_SHIFT_MONITOR`: WARNING, public price and interval available.
- `C_NO_ELIGIBLE_PEERS`, `D_INSUFFICIENT_CALIBRATION`, `G_INVALID_TERMS`, and `H_INVALID_CURVE`: ABSTAIN, all public price fields and price interval unavailable.
- No response exposed `diagnostic_candidate_not_for_use`.

## Dependency and Docker status

- `uv lock --check`: succeeded.
- `uv sync --frozen --all-groups`: succeeded using the project environment; no global packages were installed.
- Docker executable: unavailable on this machine. The Dockerfile and compose definition were inspected but **no Docker build or runtime success is claimed**.

## Data, licensing, and source-integrity audit

All six immutable files in `data/incoming/` matched the SHA-256 hashes recorded in `data/source_manifest.yaml`. The public demo reads only explicitly synthetic fixtures. CCIL originals and all CCIL-derived data remain restricted pending permission; incoming, private, processed, and private-report directories are ignored by Git configuration.

## Git audit and freeze status

This workspace is not a Git worktree: `git status`, `git ls-files`, and `git diff` cannot run. Consequently, no tracked-file audit, public repository URL, target commit hash, or frozen commit can be honestly recorded. Initialize or restore the intended repository, inspect its index for restricted files, fill the placeholders in `SUBMISSION.md`, then make the user-authorized freeze commit.

## Outstanding limitations

Real-data valuation remains blocked because supplied NSS curves are later than historical CBM trades, historical price conventions and contractual/rating coverage are incomplete, and CCIL data is restricted. The product supports a deliberately narrow synthetic fixed-rate bullet-bond scope and does not claim production readiness.
