# BondSentry

BondSentry is an evidence-led, synthetic-only research prototype for **Problem 2 — Illiquid Asset Valuation & Uncertainty Calibration** in the Yubi Engineering Campus Challenge. It demonstrates how an illiquid fixed-income workflow can combine contractual cash flows, a synthetic NSS curve, comparable-peer evidence, conformal uncertainty, stability diagnostics, and an explicit abstention policy.

It is not an investment recommendation, a production valuation service, or evidence of real-market valuation accuracy.

## Financial use case and differentiators

Illiquid bonds may have sparse or stale observations. BondSentry evaluates whether synthetic comparable evidence is sufficiently coherent to produce a synthetic estimate; otherwise it warns or abstains. Engineering differentiators include source lineage, fail-closed validation, weighted-median peer inference, leave-one-out sensitivity, calibrated synthetic intervals, public/private result separation, and reproducible scenario testing.

```mermaid
flowchart LR
    A[Synthetic fixtures] --> B[Contractual cash flows]
    B --> C[Synthetic NSS revaluation]
    D[Synthetic peers] --> E[Eligibility + similarity + weights]
    C --> F[Spread estimate]
    E --> F
    F --> G[Conformal interval + stability]
    G --> H{Decision policy}
    H -->|APPROVED / WARNING| I[Public synthetic result]
    H -->|ABSTAIN| J[Null public prices]
    I --> K[FastAPI + Streamlit]
    J --> K
```

## Technology stack

Python 3.12; uv; DuckDB; Pandas; NumPy; SciPy; FastAPI; Streamlit; Plotly; Pytest; and Hypothesis. Exact resolved versions are in `uv.lock`.

## Repository structure

| Path | Purpose |
|---|---|
| `src/bondsentry/` | Domain logic, API, dashboard, ingestion, and synthetic fixtures |
| `data/sample/` | Small committed synthetic-only demonstration fixtures |
| `data/incoming/` | Immutable local source evidence; ignored and never committed |
| `reports/public/` | Reproducible public demo, benchmark, and verification reports |
| `reports/private/` | Local data-quality reports; ignored and not redistributable |
| `scripts/` | Public demo, benchmarks, launchers, and diagnostics |
| `tests/` | Unit and integration regression tests |
| `docs/` | Architecture, methodology, governance, limitations, and AI log |

## Data sources and restrictions

`data/sample/` is explicitly synthetic and permitted for the public demonstration. The historical CBM, corporate snapshot, NSE EBP, and CCIL NSS originals are local evidence, not public fixtures. CCIL materials and every derived output are `RESTRICTED_PENDING_PERMISSION`.

Historical CBM trades span 2025-12-02 to 2026-01-02 while supplied NSS parameters are dated 2026-12-02 and 2026-12-03. No matching or earlier curve is available. BondSentry never uses a future curve; real-data valuation, calibration, and performance claims remain blocked.

## Installation

Supported environment: Python 3.12 and a current uv installation. No global Python package installation is required.

```powershell
uv lock --check
uv sync --frozen --all-groups
```

## One-command public demonstration

```powershell
uv run --locked python scripts/run_public_demo.py
```

The command reads only `data/sample/`, validates the fixtures, reconstructs synthetic NSS points, runs peer discovery/spread estimation/pricing/uncertainty/stability/decision policy, and writes public-safe evidence reports to `reports/public/`. It must complete within three minutes on the documented environment.

Docker equivalent (requires Docker Desktop; verify locally before relying on it):

```powershell
docker compose run --build --rm bondsentry
```

## API and dashboard

```powershell
.\scripts\run_api.ps1
.\scripts\run_dashboard.ps1
```

The API is synthetic-only; interactive documentation is at `http://127.0.0.1:8000/docs`. See [API documentation](docs/api_documentation.md). The dashboard has four views: valuation, comparable evidence, uncertainty/stability, and monitoring/audit. Its public interface never displays a candidate price for an abstained result.

## Automated tests and benchmarks

```powershell
.\.venv\Scripts\python.exe -m pytest
uv run --locked python scripts/run_benchmark.py
```

Benchmark results are local synthetic software measurements in `reports/public/benchmark_results.md`; they are not market-accuracy metrics.

## Mathematical methodology and invariants

See [mathematical methodology](docs/mathematical_methodology.md), [comparable-bond methodology](docs/comparable_bond_methodology.md), and [uncertainty calibration](docs/uncertainty_calibration.md). Core invariants include explicit price basis and contractual terms, finite NSS inputs with positive taus, no future curve, synthetic-only public demo data, no inferred credit rating, and no public candidate price/interval after `ABSTAIN`.

## Abstention policy and limitations

The policy can return `APPROVED`, `WARNING`, or `ABSTAIN`; abstention is a valid result, not a zero valuation. Details are in [abstention policy](docs/abstention_policy.md) and [known limitations](docs/known_limitations.md). In particular, comparable inference and conformal coverage are tested only on deterministic synthetic data.

## AI assistance acknowledgement

Interactive ChatGPT/Codex assistance was used for implementation and review. The scoped, factual record is in [AI assistance log](docs/AI_ASSISTANCE_LOG.md). All generated changes remain subject to local tests and human review.
