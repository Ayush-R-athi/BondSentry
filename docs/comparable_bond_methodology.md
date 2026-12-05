# Synthetic comparable-bond methodology

This is a synthetic engineering demonstration, not evidence of real-market valuation accuracy.

## Eligibility

Peers must be synthetic, INR, fixed-rate bullet instruments with compatible seniority, security status, and rating when the target supplies those fields. They require positive remaining maturity, a non-future trade date within the configured maximum age, and a present synthetic spread. Each rejection is retained with reason codes.

## Similarity

Each peer has six normalized contributions in `[0,1]`: maturity proximity `max(0, 1 - maturity_distance/tolerance)`, plus exact-match indicators for rating, sector, issuer, seniority, and instrument structure. The score is their unweighted arithmetic mean. Eligibility filters protect mandatory compatibility; sector and issuer remain transparent similarity features rather than automatic inclusion rules.

## Weighting and estimation

Raw weight is `exp(-age_days/tau_age) × min(1, log(1+trade_value)/log(1+reference_value)) × similarity`. Weights are normalized. Effective peer count is `1/sum(w_i²)`. The weighted median is primary because a remote spread cannot pull it as strongly as an ordinary weighted mean. Outliers are flagged from weighted absolute deviation but never silently removed.

## Stability

Each peer is removed once and the weighted-median spread and synthetic price are recomputed. Maximum absolute price/spread change is a concentration diagnostic, not a probability of correctness.
