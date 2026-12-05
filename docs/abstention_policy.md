# Abstention policy

The policy uses exactly `APPROVED`, `WARNING`, and `ABSTAIN`. Its configurable thresholds are prototype engineering choices, not Yubi, SEBI, or regulatory policy.

- `ABSTAIN`: no eligible peers, zero effective evidence, missing/unsupported target terms, invalid curve/numerical output, or no usable market evidence.
- `WARNING`: low effective peer count, stale evidence, high weighted spread dispersion, or high leave-one-peer-out price sensitivity.
- `APPROVED`: all mandatory checks pass and no warning threshold is breached.

An abstention has no fabricated spread or price.
