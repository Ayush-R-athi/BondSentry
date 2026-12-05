"""Lossless linkage helpers; raw source frames remain authoritative."""
from __future__ import annotations

import pandas as pd


def source_column(frame: pd.DataFrame, expected: str) -> str:
    """Resolve a field without changing its source-provided column name."""
    for column in frame.columns:
        if str(column).strip() == expected:
            return str(column)
    raise KeyError(f"Source field not present: {expected}")


def normalize_isin(value: object) -> str | None:
    if value is None or pd.isna(value):
        return None
    normalized = str(value).strip().upper()
    return normalized or None


def ebp_isin_mapping(issuance: pd.DataFrame, source_name: str) -> pd.DataFrame:
    """One child mapping row per comma-delimited ISIN; no economics are copied."""
    rows: list[dict[str, object]] = []
    isin_column = source_column(issuance, "ISIN")
    for _, row in issuance.iterrows():
        raw = str(row[isin_column]).strip() if row[isin_column] is not None else ""
        for ordinal, token in enumerate(raw.split(","), start=1):
            isin = normalize_isin(token)
            if isin:
                rows.append({
                    "issuance_source": source_name,
                    "issuance_source_filename": row["source_filename"],
                    "issuance_source_row_number": int(row["source_row_number"]),
                    "issuance_source_file_sha256": row["source_file_sha256"],
                    "isin_token_ordinal": ordinal,
                    "isin": isin,
                    "original_isin_cell": raw,
                })
    return pd.DataFrame(rows)
