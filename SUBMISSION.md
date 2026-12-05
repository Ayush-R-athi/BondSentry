# Problem 2 – Illiquid Asset Valuation & Uncertainty Calibration

Candidate Name: Ayush Rathi
Institution & Roll Identifier: Vellore Institute of Technology - Chennai | 23BCE1509
GitHub Repository Link: https://github.com/Ayush-R-athi/BondSentry
Target Commit Hash: 55e770c444efc24e4812185456e5d774282a075b
Final Submission Commit SHA: Submitted separately in the VIT CDC form, this file cannot contain its own commit hash.

## 1. Problem Definition

Illiquid corporate bonds can have sparse, stale, or incomparable observations. A valuation workflow must distinguish usable evidence from insufficient evidence rather than always returning a price. BondSentry is a synthetic-only prototype for that engineering problem.

## 2. Solution Approach with Use Case

For a synthetic INR fixed-rate bullet bond, the system validates contractual terms, generates cash flows, reprices with synthetic NSS parameters plus an inferred spread, discovers synthetic comparable peers, and estimates a normalized-weight weighted-median spread. It then produces synthetic conformal intervals, peer-removal stability diagnostics, and a final APPROVED, WARNING, or ABSTAIN decision.

## 3. User Interface Design

The Streamlit dashboard presents a synthetic-data disclaimer, valuation workspace, comparable-peer evidence, uncertainty/stability, and monitoring/audit views. It labels synthetic identifiers clearly, uses readable scenario names, and keeps technical evidence in expandable sections. An ABSTAIN result never displays a public candidate price or price interval.

## 4. System Architecture & Technical Approach

Python 3.12 components separate instruments, curves, peer logic, uncertainty, decisioning, evidence, FastAPI, and Streamlit. uv provides locked dependencies. The public demo reads only committed synthetic fixtures; private source ingestion retains hashes, source rows, and raw values locally.

## 5. Invariants, Concurrency & Edge Conditions

The system rejects invalid terms, non-finite NSS inputs, non-positive taus, unsupported price conventions, future curves, unknown ratings where required, and non-synthetic public peers. API result storage is process-local for the demonstration service; the project does not claim distributed concurrency or durable production state. Public serialization removes protected diagnostic candidates.

## 6. Empirical Benchmarks & Performance Metrics

`scripts/run_benchmark.py` measures local synthetic software latency for curve evaluation, cash-flow generation, peer discovery, estimation, sensitivity, conformal intervals, full pipeline execution, and in-process API health requests. The generated report contains actual p50/p95/p99, throughput, iteration, allocation, OS, Python, and dependency data. These are software benchmarks, not market-accuracy claims.

## 7. Trade-Off Analysis & Scalability Limits

The prototype prioritizes transparent fail-closed behavior over broad instrument support. It excludes callable, floating, amortizing, foreign-currency, and numerous calendar/day-count cases. Historical CBM trades (2025-12 to 2026-01) have no supplied matching or earlier NSS curve; available curves are dated 2026-12. Future curves are prohibited. CCIL files and derived data remain restricted pending permission, so real-data valuation and historical calibration are intentionally blocked.

## 8. AI Assistance Audit Log

ChatGPT/Codex assisted implementation and review; exact model/version identifiers are not stored. A Phase F review found a public ABSTAIN candidate-price exposure. The verified correction nulls public prices/intervals, keeps only protected diagnostic evidence, strips it during serialization, and adds regression tests. The original defect is not attributed to AI because local version-control history is unavailable. See `docs/AI_ASSISTANCE_LOG.md`.
