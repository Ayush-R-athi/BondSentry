# Synthetic uncertainty calibration

All results in this document are synthetic experiments. They establish neither real-market coverage nor real-world valuation accuracy.

## Split conformal method

For each eligible calibration episode, the nonconformity score is `r = |true_spread - predicted_spread|`. With `n` residuals and nominal coverage `c`, the finite-sample rank is `k = ceil((n + 1)c)`. The calibration half-width is the `k`th ordered residual. If `k > n`, or the configured minimum sample count is not met, calibration is unavailable rather than substituted with an ordinary percentile.

The current prototype requires at least 100 eligible synthetic calibration episodes. Separate global 80% and 90% calibrations are labelled global; no conditional cohort fallback is claimed.

## Price intervals

For spread estimate `s`, the interval is `[s-q, s+q]`. Both endpoints are fully repriced through the synthetic cash-flow/NSS discounting engine. Because price falls as spread rises, reported price bounds are `price(s+q)` then `price(s-q)`.

## Assumptions and limitations

Split conformal relies on exchangeability. Volatility, heavy tails, stale information, sparse peers, and sudden regime shifts can violate it; the synthetic regime experiments deliberately demonstrate coverage deterioration without retuning after evaluation. Calibration and evaluation use different fixed seeds and no evaluation episode enters calibration.
