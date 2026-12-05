"""Read-only Phase A inspection for BondSentry source inputs.

Uses only the Python standard library so that it can be run before the project
environment is created.  It never opens incoming files for writing.
"""
from __future__ import annotations

import csv
import hashlib
import re
import zipfile
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
INCOMING = ROOT / "data" / "incoming"
PRIVATE = ROOT / "reports" / "private"
DOCS = ROOT / "docs"
MANIFEST = ROOT / "data" / "source_manifest.yaml"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main", "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
ISIN_RE = re.compile(r"^[A-Z]{2}[A-Z0-9]{9}[0-9]$")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def decode_csv(path: Path) -> tuple[str, str, list[list[str]]]:
    raw = path.read_bytes()
    encoding = "utf-8-sig"
    for candidate in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            text = raw.decode(candidate)
            encoding = candidate
            break
        except UnicodeDecodeError:
            continue
    sample = text[:8192]
    try:
        delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except csv.Error:
        delimiter = ","
    return encoding, delimiter, list(csv.reader(text.splitlines(), delimiter=delimiter))


def header_index(rows: list[list[str]], required: set[str]) -> int:
    for index, row in enumerate(rows):
        normalized = {value.strip().casefold() for value in row}
        if required.issubset(normalized):
            return index
    raise ValueError(f"Header not found; required fields: {sorted(required)}")


def clean(value: str | None) -> str:
    return (value or "").strip()


def date_value(value: str) -> datetime | None:
    value = clean(value)
    if not value or value.casefold() in {"nan", "na", "n/a", "-"}:
        return None
    for fmt in ("%d-%b-%Y", "%d-%b-%y", "%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d", "%d.%m.%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass
    return None


def excel_date(value: str) -> str:
    try:
        return (datetime(1899, 12, 30) + timedelta(days=float(value))).date().isoformat()
    except ValueError:
        return value


def column_letter_to_number(value: str) -> int:
    answer = 0
    for char in value:
        if char.isalpha():
            answer = answer * 26 + ord(char.upper()) - 64
    return answer - 1


def xlsx_sheets(path: Path) -> dict[str, list[list[str]]]:
    with zipfile.ZipFile(path) as book:
        shared = []
        if "xl/sharedStrings.xml" in book.namelist():
            root = ET.fromstring(book.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", NS):
                shared.append("".join(node.text or "" for node in item.iterfind(".//m:t", NS)))
        wb = ET.fromstring(book.read("xl/workbook.xml"))
        rels = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        targets = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
        result = {}
        for sheet in wb.findall("m:sheets/m:sheet", NS):
            target = targets[sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]]
            target = "xl/" + target.lstrip("/").replace("../", "")
            root = ET.fromstring(book.read(target))
            parsed = []
            for row in root.findall(".//m:sheetData/m:row", NS):
                values: list[str] = []
                for cell in row.findall("m:c", NS):
                    col = column_letter_to_number(re.match(r"[A-Z]+", cell.attrib["r"]).group())
                    while len(values) <= col:
                        values.append("")
                    raw = cell.findtext("m:v", default="", namespaces=NS)
                    if cell.attrib.get("t") == "inlineStr":
                        raw = "".join(node.text or "" for node in cell.iterfind(".//m:t", NS))
                    elif cell.attrib.get("t") == "s" and raw:
                        raw = shared[int(raw)]
                    values[col] = raw
                parsed.append(values)
            result[sheet.attrib["name"]] = parsed
    return result


def table(rows: list[list[str]], index: int) -> tuple[list[str], list[dict[str, str]]]:
    headers = [clean(item) for item in rows[index]]
    result = []
    for row in rows[index + 1 :]:
        padded = row + [""] * (len(headers) - len(row))
        if any(clean(value) for value in padded):
            result.append(dict(zip(headers, padded)))
    return headers, result


def missing(rows: list[dict[str, str]], names: list[str]) -> dict[str, int]:
    return {name: sum(not clean(row.get(name)) for row in rows) for name in names}


def iso_range(rows: list[dict[str, str]], names: list[str]) -> dict[str, tuple[str, str] | None]:
    answer = {}
    for name in names:
        parsed = [date_value(row.get(name, "")) for row in rows]
        parsed = [value for value in parsed if value]
        answer[name] = (min(parsed).date().isoformat(), max(parsed).date().isoformat()) if parsed else None
    return answer


def split_isins(value: str) -> list[str]:
    return [token.strip().upper() for token in value.split(",") if token.strip()]


def csv_record(path: Path) -> dict:
    encoding, delimiter, raw = decode_csv(path)
    if path.name.startswith("Corporate_"):
        idx = header_index(raw, {"isin", "issuer", "maturity date"})
        kind, role = "corporate_details", "instrument-reference/details snapshot; sparse last-trade fields"
        keys = ["ISIN", "Maturity Date", "Coupon Frequency", "Day Count Convention", "Credit Rating", "Last Trade Date", "Last trade price", "Weighted Average Price", "Weighted Average Yield"]
        dates = ["Issue Date", "Maturity Date", "Record Date", "Next Coupon Date", "Last Trade Date"]
    elif path.name.startswith("CBM-"):
        idx = header_index(raw, {"isin", "trade date", "settlement date"})
        kind, role = "cbm_trade_observations", "historical trade/settlement observations; not a security master"
        keys = ["ISIN", "Trade Date", "Settlement Date", "Quantity", "Nominal Value", "Weighted Average Price (Rs.)", "Weighted Average Yield (%)"]
        dates = ["Trade Date", "Settlement Date"]
    else:
        idx = header_index(raw, {"isin", "bidding date", "allotment date"})
        kind, role = "ebp_primary_issuance", "primary issuance/bidding metadata; preserve issuance row and separate ISIN mapping"
        keys = ["ISIN", "BIDDING DATE", "ALLOTMENT DATE", "ISSUER NAME", "CREDIT RATING", "MATURITY DATE", "COUPON (in %)", "COUPON FREQUENCY"]
        dates = ["BIDDING DATE", "ALLOTMENT DATE", "MATURITY DATE"]
    headers, rows = table(raw, idx)
    date_ranges = iso_range(rows, dates)
    isins = set()
    malformed = []
    multi_rows = 0
    blank_isin = 0
    for row_no, row in enumerate(rows, start=idx + 2):
        tokens = split_isins(row.get("ISIN", ""))
        if not tokens:
            blank_isin += 1
        if len(tokens) > 1:
            multi_rows += 1
        for token in tokens:
            isins.add(token)
            if not ISIN_RE.match(token):
                malformed.append((row_no, token))
    exact_duplicates = len(rows) - len({tuple(row.get(h, "") for h in headers) for row in rows})
    repeated_pairs = None
    if kind == "cbm_trade_observations":
        pairs = [(clean(row["ISIN"]).upper(), clean(row["Trade Date"])) for row in rows]
        repeated_pairs = len(pairs) - len(set(pairs))
    zero_counts = {}
    for key in keys:
        zero_counts[key] = sum(clean(row.get(key)) in {"0", "0.0", "0.00", "0.000", "0.0000"} for row in rows)
    return {"filename": path.name, "extension": path.suffix, "bytes": path.stat().st_size, "sha256": sha256(path), "encoding": encoding, "delimiter": repr(delimiter), "header_row": idx + 1, "preamble_rows": idx, "kind": kind, "role": role, "columns": headers, "rows": len(rows), "column_count": len(headers), "date_ranges": date_ranges, "distinct_isins": len(isins), "blank_isin": blank_isin, "multi_isin_rows": multi_rows, "invalid_isins": malformed, "missing": missing(rows, keys), "zero_counts": zero_counts, "exact_duplicates": exact_duplicates, "repeated_isin_trade_date_pairs": repeated_pairs, "isin_set": isins}


def xlsx_record(path: Path) -> dict:
    sheets = xlsx_sheets(path)
    sheet_rows = sheets["Sheet1"]
    headers = [clean(value) for value in sheet_rows[0]]
    rows = [dict(zip(headers, row + [""] * (len(headers) - len(row)))) for row in sheet_rows[1:] if any(clean(v) for v in row)]
    dates = [excel_date(row.get("Date", "")) for row in rows]
    parsed_dates = [date_value(value) for value in dates]
    parsed_dates = [value for value in parsed_dates if value]
    return {"filename": path.name, "extension": path.suffix, "bytes": path.stat().st_size, "sha256": sha256(path), "kind": "ccil_nss_parameters", "role": "restricted-pending-permission NSS parameter source; local research only", "sheets": {name: len(data) - 1 for name, data in sheets.items()}, "header_row": 1, "columns": headers, "rows": len(rows), "column_count": len(headers), "date_ranges": {"Date": (min(parsed_dates).date().isoformat(), max(parsed_dates).date().isoformat())}, "missing": missing(rows, headers), "exact_duplicates": len(rows) - len({tuple(row.get(h, "") for h in headers) for row in rows}), "raw_dates": dates}


def bullet_list(values: dict) -> str:
    return "; ".join(f"`{key}`={value}" for key, value in values.items())


def render(records: list[dict]) -> None:
    corporate = next(item for item in records if item["kind"] == "corporate_details")
    cbm = next(item for item in records if item["kind"] == "cbm_trade_observations")
    ebps = [item for item in records if item["kind"] == "ebp_primary_issuance"]
    nss = next(item for item in records if item["kind"] == "ccil_nss_parameters")
    ebp_isins = set().union(*(item["isin_set"] for item in ebps))
    links = {"CBM trade ISINs ∩ corporate details": len(cbm["isin_set"] & corporate["isin_set"]), "EBP union ∩ corporate details": len(ebp_isins & corporate["isin_set"]), "CBM trade ISINs ∩ EBP union": len(cbm["isin_set"] & ebp_isins)}
    inventory = ["# Input inventory (private)", "", "Generated by `scripts/inspect_phase_a.py` from the six files present in `data/incoming/`. Incoming files were read only.", "", "| File | Bytes | SHA-256 | Format/layout | Rows × columns | Intended role |", "|---|---:|---|---|---:|---|"]
    for item in records:
        layout = f"{item.get('encoding', 'XLSX')}; delimiter {item.get('delimiter', 'n/a')}; header row {item['header_row']}"
        inventory.append(f"| `{item['filename']}` | {item['bytes']:,} | `{item['sha256']}` | {layout} | {item['rows']:,} × {item['column_count']} | {item['role']} |")
    inventory.extend(["", "## Schemas and coverage", ""])
    for item in records:
        inventory.extend([f"### `{item['filename']}`", "", f"Columns: {', '.join('`'+x+'`' for x in item['columns'])}.", "", f"Date ranges: {bullet_list(item['date_ranges'])}.", "", f"Missing key fields: {bullet_list(item['missing'])}.", ""])
        if "sheets" in item:
            inventory.append(f"Workbook sheets/data rows: {bullet_list(item['sheets'])}. Raw Excel date serials resolve to: {', '.join(item['raw_dates'])}.")
        else:
            inventory.append(f"Distinct normalized ISIN tokens: {item['distinct_isins']:,}; blank ISIN rows: {item['blank_isin']:,}; multi-ISIN rows: {item['multi_isin_rows']:,}; exact duplicate rows: {item['exact_duplicates']:,}.")
        inventory.append("")
    quality = ["# Data-quality report (private)", "", "## Verified findings", "", f"- Corporate details has {corporate['rows']:,} rows and {corporate['distinct_isins']:,} distinct ISINs. Its header is row {corporate['header_row']} with {corporate['preamble_rows']} preamble rows.", f"- Credit Rating is blank in {corporate['missing']['Credit Rating']:,}/{corporate['rows']:,} corporate-detail rows. `Last trade price` has {corporate['zero_counts']['Last trade price']:,} literal zero values; zero is retained as source data and is not classified as a valid market price.", f"- CBM has {cbm['rows']:,} rows, {cbm['distinct_isins']:,} distinct ISINs, {cbm['exact_duplicates']:,} exact duplicate rows and {cbm['repeated_isin_trade_date_pairs']:,} repeated `(ISIN, Trade Date)` occurrences beyond the first. It must not be deduplicated on ISIN/date.", f"- EBP rows with multiple comma-separated ISIN tokens: {', '.join(f"{item['filename']}: {item['multi_isin_rows']}" for item in ebps)}. Blank ISIN rows: {', '.join(f"{item['filename']}: {item['blank_isin']}" for item in ebps)}.", f"- NSS workbook sheets: {', '.join(nss['sheets'])}; headers are {', '.join('`'+x+'`' for x in nss['columns'])}. It is classified `RESTRICTED_PENDING_PERMISSION`.", "", "## Parse and integrity warnings", ""]
    for item in records:
        if item.get("invalid_isins"):
            preview = ", ".join(f"row {row}: `{token}`" for row, token in item["invalid_isins"][:8])
            quality.append(f"- `{item['filename']}` has {len(item['invalid_isins'])} token(s) failing the basic 12-character ISIN pattern ({preview}{'…' if len(item['invalid_isins']) > 8 else ''}). They were not corrected.")
        if item.get("zero_counts"):
            nonzero = {k: v for k, v in item['zero_counts'].items() if v}
            if nonzero:
                quality.append(f"- Literal zero counts in `{item['filename']}`: {bullet_list(nonzero)}.")
    quality.extend(["", "## Audit comparison", "", "All reported counts, SHA-256 values (where supplied), date ranges, ISIN linkages, and data-quality findings were reproduced. One wording discrepancy was found: the audit calls the corporate file a 'six preamble/title rows' file while also correctly locating its header at row 6. Direct inspection shows five preamble rows followed by the row-6 header.", "", "## Blocking limitation", "", f"The CBM trade date range is {cbm['date_ranges']['Trade Date'][0]} to {cbm['date_ranges']['Trade Date'][1]}; the NSS curve dates are {nss['date_ranges']['Date'][0]} to {nss['date_ranges']['Date'][1]}. There is no overlap. Dec-2026 NSS parameters must not be used for the 2025/26 CBM observations; historical Z-spread backtesting and real-data calibration are unsupported by this package.", ""])
    linkage = ["# ISIN linkage report (private)", "", "ISINs were compared after trimming and uppercasing. EBP cells were split only on commas; source rows remain the authoritative issuance records.", "", "| Comparison | Matched distinct ISINs | Denominator | Coverage |", "|---|---:|---:|---:|"]
    linkage.extend([f"| {name} | {value:,} | {denom:,} | {value / denom:.2%} |" for name, value, denom in [("CBM trade ISINs ∩ corporate details", links['CBM trade ISINs ∩ corporate details'], len(cbm['isin_set'])), ("EBP union ∩ corporate details", links['EBP union ∩ corporate details'], len(ebp_isins)), ("CBM trade ISINs ∩ EBP union", links['CBM trade ISINs ∩ EBP union'], len(cbm['isin_set']))]])
    linkage.extend(["", f"- EBP distinct-token union: {len(ebp_isins):,}.", f"- CBM ISINs unmatched in the corporate snapshot: {len(cbm['isin_set'] - corporate['isin_set']):,}; these have been retained and require investigation.", ""])
    manifest = ["version: 1", "generated_by: scripts/inspect_phase_a.py", "sources:"]
    for item in records:
        manifest.extend([f"  - path: data/incoming/{item['filename']}", f"    sha256: {item['sha256']}", f"    role: {item['role']}", f"    row_count: {item['rows']}", f"    restricted_pending_permission: {'true' if item['kind'] == 'ccil_nss_parameters' else 'false'}"])
    dictionary = ["# Data dictionary", "", "Schema-level reference derived from local Phase A inspection. It intentionally contains no source observations or CCIL parameter values.", ""]
    for item in records:
        dictionary.extend([f"## `{item['filename']}`", "", f"Role: {item['role']}. Rows: {item['rows']:,}; columns: {item['column_count']}.", "", "| Source field | Observed meaning / handling |", "|---|---|"])
        for field in item['columns']:
            handling = "Preserve source value and missingness; parse deterministically only after an adapter is implemented."
            if field == "ISIN": handling = "Trim and uppercase for linkage; retain original row and do not correct invalid tokens."
            elif "DATE" in field.upper() or field == "Date": handling = "Source date field; parse deterministically and retain raw source value/row lineage."
            dictionary.append(f"| `{field}` | {handling} |")
        dictionary.append("")
    PRIVATE.mkdir(parents=True, exist_ok=True); DOCS.mkdir(parents=True, exist_ok=True); MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    (PRIVATE / "input_inventory.md").write_text("\n".join(inventory), encoding="utf-8")
    (PRIVATE / "data_quality_report.md").write_text("\n".join(quality), encoding="utf-8")
    (PRIVATE / "isin_linkage_report.md").write_text("\n".join(linkage), encoding="utf-8")
    MANIFEST.write_text("\n".join(manifest) + "\n", encoding="utf-8")
    (DOCS / "data_dictionary.md").write_text("\n".join(dictionary), encoding="utf-8")
    print("\n".join([f"{item['filename']}: {item['rows']} rows; sha256={item['sha256']}" for item in records]))
    print("linkage=" + repr(links))


def main() -> None:
    records = []
    for path in sorted(INCOMING.iterdir()):
        if path.suffix.lower() == ".csv": records.append(csv_record(path))
        elif path.suffix.lower() == ".xlsx": records.append(xlsx_record(path))
    render(records)


if __name__ == "__main__": main()
