# Architecture — Phase C

`ingestion/` reads immutable originals and produces private diagnostics with source lineage. `instruments/` validates contractual terms, creates unadjusted contractual coupon schedules, calculates year fractions, and produces cash flows. `curves/` contains unit-aware NSS mathematics and declared-compounding discounting. `valuation/` contains a basis-aware synthetic yield solver.

The boundary between source evidence and synthetic examples is strict: `synthetic.py`, `synthetic_demo.py`, and `data/sample/` are independent fixtures. No synthetic value comes from incoming rows or CCIL parameters.

No Phase C module may use the restricted CCIL workbook to value the historical CBM data.

Phase D adds a synthetic-only peer layer: `peers/` performs eligibility, feature-level similarity, and weights; `valuation/engine.py` performs synthetic spread-to-price inference; `decisions/` applies fail-closed policy; and `evidence/` produces append-only records. This layer never reads the CBM trade tape for spread estimation.
