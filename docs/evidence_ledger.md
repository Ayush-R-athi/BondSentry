# Evidence ledger

Every synthetic inference produces a reproducible record with a deterministic valuation ID and configuration hash. The record carries the synthetic classification, target, valuation date, selected/rejected peers and reasons, similarity contributions, weight components, effective peer count, spread, price, sensitivity, decision, curve/model versions, and configuration hash.

`AuditLedger` writes JSON Lines in append mode only. It does not contain real source observations. Identical inputs and configuration reproduce the same evidence object; appending records preserves prior lines.
