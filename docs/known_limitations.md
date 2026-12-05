# Known limitations — Phase C

- No real-data Z-spread valuation, peer estimation, conformal calibration, or historical accuracy claim is implemented.
- CBM trade dates have no supplied matching or earlier CCIL curve. Future curves are rejected.
- CCIL inputs and every CCIL-derived output remain restricted pending permission.
- Corporate snapshot ratings are missing; ratings are not inferred.
- Source price clean/dirty basis is not verified. The yield solver requires an explicit declared basis.
- No holiday calendar, business-day adjustment, callable/puttable, floating-rate, amortizing, defaulted, foreign-currency, or ACT/ACT ICMA support exists.
- `30by360` from the local source is intentionally unsupported because it is ambiguous.
- Comparable-bond inference is tested only on fabricated deterministic peers. Its weights, thresholds, and sensitivity diagnostic are engineering choices, not evidence of real-market performance or probability of correctness.
- Split-conformal intervals are synthetic global calibrations. Exchangeability can fail under time dependence, liquidity changes, and regime shifts; synthetic empirical coverage must not be presented as real-market coverage.
- Calibration-health thresholds and scenario outcomes are synthetic prototype diagnostics. They do not establish production monitoring suitability or real-world valuation reliability.
