# Mathematical methodology — Phase C

All current valuation examples are synthetic engineering demonstrations, not real-market validation.

## Contractual cash flows

Supported instruments are INR, fixed-rate, bullet-redemption bonds with explicit coupon, maturity, frequency, day-count, settlement date, and clean/dirty price basis. Coupon cash flow is `face_value × annual_coupon_rate × year_fraction`; the final payment adds principal exactly once.

Implemented day counts are ACT/365F, ACT/360, ACT/ACT ISDA, and explicitly labelled 30E/360. The local corporate label `ACTUALby365` maps to ACT/365F. `30by360` is ambiguous and is rejected rather than assumed to mean 30E/360.

## Curve and discounting

The NSS spot-rate formula is `β0 + β1L(m/τ1) + β2[L(m/τ1)-exp(-m/τ1)] + β3[L(m/τ2)-exp(-m/τ2)]`, where `L(x)=(1-exp(-x))/x` and `L(0)=1`. Parameters require finite values and positive taus. Rate units are explicitly decimal or percent and are converted only by declaration.

Discount factors are continuous `exp(-rt)`, annual effective `(1+r)^(-t)`, or periodic `(1+r/m)^(-mt)`. A curve declares its date and maturity range; future curves and out-of-range maturities are rejected.

## Yield mathematics

Synthetic bond prices use `sum(CF_i / (1+y/m)^(m t_i))`. Brent's method solves the inverse yield only with an explicit price basis. Clean price equals dirty price minus accrued interest.

## Synthetic peer inference

The Phase D synthetic estimate is the normalized-weight weighted median of synthetic peer spreads. Raw peer weight is recency × liquidity × similarity; effective peer count is `1/sum(w²)`. For each leave-one-peer-out case, the engine recomputes the weighted-median spread and synthetic NSS-plus-spread cash-flow price. These are stability diagnostics only, not measures of valuation correctness.

## Synthetic split-conformal intervals

Phase E calibrates absolute synthetic spread residuals using the finite-sample split-conformal rank `ceil((n+1)(1-alpha))`. It converts spread bounds into price bounds by full synthetic revaluation, reversing endpoints because price declines with spread. Calibration is refused below the configured sample minimum or where a finite-sample quantile is unavailable.
