# Data governance — Phase B

`data/incoming/` contains user-supplied originals and is ignored by Git. Ingestion reads it without mutation and records source filename, SHA-256 and original source row number.

The CCIL NSS workbook and every CCIL-derived output are classified `RESTRICTED_PENDING_PERMISSION`. They remain in private local paths and must not be committed, redistributed, or used in a public fixture unless reuse permission is verified.

NSE and EBP sources also require source-specific reuse checks. Public fixtures are independently generated and carry `is_synthetic=true`; they must never be represented as observations from incoming sources.
