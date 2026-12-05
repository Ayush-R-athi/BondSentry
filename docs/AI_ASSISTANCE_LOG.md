# AI assistance log

## Scope

ChatGPT and Codex interactive assistance were used during the phased implementation, testing, documentation, and dashboard refinement of BondSentry. The exact model/version identifiers are not recorded in this repository, so none are asserted here. No other AI tools are recorded as used for this project.

## Human review and verification

The user supplied phased specifications and reviewed results. AI-assisted changes were validated with deterministic unit/integration tests, scenario checks, and manual engineering review. Synthetic results are not represented as real-market validation.

## Recorded defect and correction

During the Phase F review, an `ABSTAIN` outcome (`D_INSUFFICIENT_CALIBRATION`) still exposed an intermediate calculated price in a public-facing result. The review identified that as potentially misleading. Codex then implemented the verified correction: public fair, clean, and dirty prices and the price interval become null for `ABSTAIN`; the intermediate value is retained only as protected `diagnostic_candidate_not_for_use` evidence; public serialization strips that field; and regression tests cover the behavior.

This log does not attribute the original defect to AI because the repository lacks retained version-control history establishing authorship. It records the AI-assisted correction and the subsequent test verification.

## Boundaries

AI assistance did not authorize use or redistribution of restricted CCIL data. Unknown terms, ratings, conventions, and incompatible curve dates remain fail-closed. Final submission, repository publication, and commit creation remain human-controlled actions.
