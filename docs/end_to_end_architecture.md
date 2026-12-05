# Unified synthetic valuation architecture

`application/valuation_service.py` is the single orchestration boundary. It validates the synthetic target; discovers and weights compatible synthetic peers; estimates a robust spread; reprices cash flows using synthetic NSS plus spread; applies split-conformal spread and full-revaluation price intervals; evaluates inference-time evidence health; combines decisions with explicit priority; and writes one append-only evidence record when a ledger is supplied.

Rate values must declare units. Decimal rate, percent, and basis-point conversions are explicit: one basis point equals `0.0001` decimal. Coupon, synthetic spread, NSS parameters, conformal residuals, and sensitivity all use declared decimal-rate units. Discounting declares annual-effective compounding.

Retrospective coverage health is emitted as metadata only after evaluation outcomes exist. It must not change an earlier valuation decision, which uses inference-time evidence only.
