# Calibration health monitoring

## Inference-time evidence health

Available at valuation time: peer age, effective peer count, weighted spread dispersion, minimum similarity, peer-removal sensitivity, and relative interval width. The result is `HEALTHY`, `WARNING`, or `SEVERE`; it is a transparent reliability diagnostic, not a probability of correctness.

## Retrospective calibration health

Available only after outcomes: empirical coverage relative to nominal coverage and abstention rate. Severe synthetic coverage deterioration is shown for regime-shift experiments, but cannot be fed back to change an earlier valuation decision. It may inform a future monitoring review.

Thresholds are prototype engineering choices, not Yubi, SEBI, or regulatory policy.
