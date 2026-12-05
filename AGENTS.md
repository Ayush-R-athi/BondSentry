# BondSentry working rules

- Treat `data/incoming/` as immutable, local source evidence. Never rename, edit, move, or commit it.
- Keep `data/private/`, `data/processed/`, and `reports/private/` local and ignored by Git.
- Preserve source filename, SHA-256, row number, raw columns, and missing values in all ingestion outputs.
- CCIL NSS source data and all derived data are `RESTRICTED_PENDING_PERMISSION`.
- Do not use a future curve, and do not join the 2026-12 NSS observations to the 2025/26 CBM tape.
- Do not present synthetic fixtures or tests as real-market validation.
- Fail closed: unknown ratings, price conventions, or contractual terms remain unknown.
