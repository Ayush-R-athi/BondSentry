# Deterministic synthetic scenario matrix

| Scenario | Expected result | Verified result |
|---|---|---|
| A: recent stable peers | APPROVED | APPROVED |
| B: stale Phase D peers | WARNING | WARNING (`STALE_MARKET_EVIDENCE`) |
| C: no peers | ABSTAIN | ABSTAIN |
| D: insufficient calibration | ABSTAIN | ABSTAIN |
| E: dominant peer | WARNING/ABSTAIN | WARNING (low effective count, high sensitivity) |
| F: regime-shift monitor | WARNING/ABSTAIN | WARNING valuation; retrospective health is SEVERE |
| G: missing coupon | ABSTAIN | ABSTAIN |
| H: invalid curve | ABSTAIN | ABSTAIN |

All scenario values are synthetic. The regime-shift health is retrospective metadata, not future-data input to an earlier valuation.
