"""Private aggregate diagnostics generated from source-preserving frames."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .normalization import ebp_isin_mapping, normalize_isin, source_column
from .readers import SourceFrame


def _field(frame: pd.DataFrame, expected: str) -> pd.Series:
    return frame[source_column(frame, expected)]


def _isin_set(frame: pd.DataFrame, field: str = "ISIN") -> set[str]:
    return {value for value in (normalize_isin(item) for item in _field(frame, field)) if value}


def _write(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def generate_private_reports(sources: dict[str, SourceFrame], output: Path) -> None:
    cbm = sources["cbm_trades"].frame
    corporate = sources["corporate_details"].frame
    ebp_sources = [sources[name].frame for name in ("ebp_2024_2025", "ebp_2025_2026", "ebp_2026_2027")]
    maps = [ebp_isin_mapping(frame, name) for frame, name in zip(ebp_sources, ("ebp_2024_2025", "ebp_2025_2026", "ebp_2026_2027"), strict=True)]
    ebp_mapping = pd.concat(maps, ignore_index=True)
    cbm_isins, corp_isins, ebp_isins = _isin_set(cbm), _isin_set(corporate), set(ebp_mapping["isin"])

    overlap = [
        "# ISIN overlap report", "",
        "Comparisons trim and uppercase ISINs. EBP mapping splits comma-separated cells while preserving issuance row lineage.", "",
        "| Comparison | Match | Denominator | Coverage |", "|---|---:|---:|---:|",
    ]
    for label, numerator, denominator in [
        ("CBM trades ∩ corporate snapshot", len(cbm_isins & corp_isins), len(cbm_isins)),
        ("EBP union ∩ corporate snapshot", len(ebp_isins & corp_isins), len(ebp_isins)),
        ("CBM trades ∩ EBP union", len(cbm_isins & ebp_isins), len(cbm_isins)),
    ]:
        overlap.append(f"| {label} | {numerator:,} | {denominator:,} | {numerator / denominator:.2%} |")
    overlap.extend(["", f"EBP mapping rows: {len(ebp_mapping):,}; distinct mapped ISINs: {len(ebp_isins):,}."])
    _write(output / "isin_overlap_report.md", overlap)

    unmatched = sorted(cbm_isins - corp_isins)
    _write(output / "unmatched_trade_isins.md", ["# Unmatched CBM trade ISINs", "", f"{len(unmatched):,} of {len(cbm_isins):,} CBM ISINs do not occur in the corporate snapshot. These observations are retained; absence is not a deletion rule.", "", "## ISINs", "", *[f"- `{value}`" for value in unmatched]])

    contractual_fields = ["Maturity Date", "Coupon Frequency", "Day Count Convention", "Next Coupon Date"]
    missing_lines = ["# Missing contractual information report", "", "Corporate snapshot terms are a 2026-12-03 reference snapshot, not evidence of historical availability.", "", "| Field | Missing records | Populated records |", "|---|---:|---:|"]
    for field in contractual_fields:
        missing = _field(corporate, field).astype("string").str.strip().eq("").sum()
        missing_lines.append(f"| `{field}` | {missing:,} | {len(corporate) - missing:,} |")
    matched = corporate[_field(corporate, "ISIN").map(normalize_isin).isin(cbm_isins)]
    missing_lines.extend(["", f"The snapshot contains {len(matched):,} records whose ISINs also occur in CBM. No missing term is inferred from descriptions."])
    _write(output / "missing_contractual_information_report.md", missing_lines)

    rating_missing = _field(corporate, "Credit Rating").astype("string").str.strip().eq("").sum()
    _write(output / "rating_availability_report.md", ["# Rating availability report", "", f"Corporate snapshot `Credit Rating`: {len(corporate) - rating_missing:,}/{len(corporate):,} populated; {rating_missing:,}/{len(corporate):,} missing.", "", "No rating is imputed. EBP ratings are issuance metadata and lack independently established as-of-date suitability for historical CBM use."])

    raw_columns = [column for column in cbm.columns if column not in {"source_filename", "source_row_number", "source_file_sha256"}]
    exact_mask = cbm.duplicated(subset=raw_columns, keep=False)
    cbm_isin, cbm_trade_date = source_column(cbm, "ISIN"), source_column(cbm, "Trade Date")
    pair_counts = cbm.assign(_isin=cbm[cbm_isin].map(normalize_isin)).groupby(["_isin", cbm_trade_date], dropna=False).size()
    repeated_pairs = pair_counts[pair_counts > 1]
    repeated_excess = int((repeated_pairs - 1).sum())
    duplicate_lines = ["# Duplicate observation report", "", f"Exact duplicate source rows: {int(exact_mask.sum()):,}. No automatic row removal occurred.", f"Repeated `(ISIN, Trade Date)` groups: {len(repeated_pairs):,}; repeated occurrences beyond first: {repeated_excess:,}.", "", "Repeated ISIN/date rows are classified as legitimate multiple observations unless all original CBM fields match exactly. Their source row numbers remain preserved by the reader.", "", "| ISIN | Trade Date | Source rows | Observation count |", "|---|---|---|---:|"]
    repeated_frame = cbm.assign(_isin=cbm[cbm_isin].map(normalize_isin)).groupby(["_isin", cbm_trade_date], dropna=False).agg(rows=("source_row_number", lambda values: ", ".join(map(str, values))), count=(cbm_isin, "size")).reset_index()
    for _, row in repeated_frame[repeated_frame["count"] > 1].sort_values(["_isin", cbm_trade_date]).iterrows():
        duplicate_lines.append(f"| `{row['_isin']}` | {row[cbm_trade_date]} | {row['rows']} | {row['count']} |")
    _write(output / "duplicate_observation_report.md", duplicate_lines)

    trade_dates = pd.to_datetime(cbm[cbm_trade_date], dayfirst=True, errors="raise").dt.normalize().drop_duplicates().sort_values()
    curve_dates = pd.to_datetime(sources["ccil_nss"].frame["Date"], dayfirst=True, errors="raise").dt.normalize().drop_duplicates().sort_values()
    coverage_rows = []
    for trade_date in trade_dates:
        eligible = curve_dates[curve_dates <= trade_date]
        eligible_date = eligible.max().date().isoformat() if len(eligible) else ""
        coverage_rows.append({"trade_date": trade_date.date().isoformat(), "permitted_curve_date": eligible_date, "coverage_status": "MATCHED_OR_EARLIER" if eligible_date else "NO_MATCHING_OR_EARLIER_CURVE"})
    coverage = pd.DataFrame(coverage_rows)
    coverage.to_csv(output / "required_curve_dates.csv", index=False)
    lines = ["# Curve/trade date coverage", "", "Curve eligibility requires a curve date on or before the trade date. Future curves are prohibited.", "", f"Distinct trade dates: {len(trade_dates):,}; supplied curve dates: {', '.join(date.date().isoformat() for date in curve_dates)}.", f"Dates with an eligible curve: {(coverage['coverage_status'] == 'MATCHED_OR_EARLIER').sum():,}; without one: {(coverage['coverage_status'] == 'NO_MATCHING_OR_EARLIER_CURVE').sum():,}.", "", "| Trade date | Permitted curve date | Status |", "|---|---|---|"]
    lines.extend(f"| {row.trade_date} | {row.permitted_curve_date or '—'} | {row.coverage_status} |" for row in coverage.itertuples(index=False))
    lines.extend(["", "No CBM trade date may be paired with the supplied Dec-2026 curve. Real-data Z-spread valuation and historical calibration remain blocked."])
    _write(output / "curve_trade_date_coverage.md", lines)
