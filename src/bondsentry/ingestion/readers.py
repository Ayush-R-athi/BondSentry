"""Actual readers for the six inspected sources; readers never write sources."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class SourceFrame:
    name: str
    path: Path
    sha256: str
    header_row: int
    frame: pd.DataFrame
    restricted: bool = False


def file_sha256(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _with_lineage(frame: pd.DataFrame, path: Path, header_row: int) -> pd.DataFrame:
    result = frame.copy()
    # Header row is one-indexed; the first data record follows it.
    result["source_filename"] = path.name
    result["source_row_number"] = range(header_row + 1, header_row + 1 + len(result))
    result["source_file_sha256"] = file_sha256(path)
    return result


def read_csv(path: Path, *, header_row: int = 1, name: str) -> SourceFrame:
    frame = pd.read_csv(path, header=header_row - 1, encoding="utf-8-sig", dtype="string", keep_default_na=False)
    return SourceFrame(name, path, file_sha256(path), header_row, _with_lineage(frame, path, header_row))


def read_nss_xlsx(path: Path) -> SourceFrame:
    frame = pd.read_excel(path, sheet_name="Sheet1", dtype="string", keep_default_na=False)
    return SourceFrame("ccil_nss", path, file_sha256(path), 1, _with_lineage(frame, path, 1), restricted=True)


def read_incoming(incoming: Path) -> dict[str, SourceFrame]:
    files = {path.name: path for path in incoming.iterdir() if path.is_file()}
    sources = {
        "cbm_trades": read_csv(files["CBM-Listed-Mandatory-04-12-2025-to-04-01-2026.csv"], name="cbm_trades"),
        "corporate_details": read_csv(files["Corporate_bond_report_03-Dec-2026.csv"], header_row=6, name="corporate_details"),
        "ebp_2024_2025": read_csv(files["NSE EBP - Issuances-2024-2025-04-Dec-2026.csv"], name="ebp_2024_2025"),
        "ebp_2025_2026": read_csv(files["NSE EBP - Issuances-2025-2026-04-Dec-2026.csv"], name="ebp_2025_2026"),
        "ebp_2026_2027": read_csv(files["NSE EBP - Issuances-2026-2027-04-Dec-2026.csv"], name="ebp_2026_2027"),
        "ccil_nss": read_nss_xlsx(files["NSS ZCYC_2026-12-04 (1).xlsx"]),
    }
    return sources
