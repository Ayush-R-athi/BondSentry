# Unified decision engine

The engine has exactly three statuses.

- `APPROVED` requires valid synthetic terms/curve, usable peers, a finite price, and an available valid calibrated interval without unresolved warnings.
- `WARNING` exposes a mathematically available result with stale, concentrated, unstable, dispersed, or wide-interval evidence.
- `ABSTAIN` is returned for unsupported terms, invalid curve, no eligible peers, failed valuation, insufficient calibration, or invalid interval.

Priority is explicit: `ABSTAIN` dominates; an existing `WARNING` cannot be promoted to `APPROVED` merely because a later component is healthy.
