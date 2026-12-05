from pathlib import Path

from bondsentry.ingestion.readers import read_incoming


def test_inspected_source_shapes_and_lineage_are_preserved() -> None:
    sources = read_incoming(Path("data/incoming"))
    cbm = sources["cbm_trades"].frame
    corporate = sources["corporate_details"].frame
    assert len(cbm) == 3336
    assert len(corporate) == 3705
    assert sources["corporate_details"].header_row == 6
    assert corporate["source_row_number"].iloc[0] == 7
    assert cbm["source_row_number"].iloc[0] == 2
    assert set(["source_filename", "source_row_number", "source_file_sha256"]).issubset(cbm.columns)


def test_repeated_isin_date_observations_are_retained() -> None:
    cbm = read_incoming(Path("data/incoming"))["cbm_trades"].frame
    isin = next(column for column in cbm if column.strip() == "ISIN")
    trade_date = next(column for column in cbm if column.strip() == "Trade Date")
    repeats_beyond_first = (cbm.groupby([isin, trade_date]).size().sub(1).clip(lower=0)).sum()
    assert repeats_beyond_first == 309
