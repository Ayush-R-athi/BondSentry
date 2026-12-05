import pandas as pd
from pathlib import Path

from bondsentry.ingestion.normalization import ebp_isin_mapping
from bondsentry.synthetic import synthetic_trade_fixture


def test_synthetic_fixture_is_labelled() -> None:
    assert synthetic_trade_fixture()["is_synthetic"].eq(True).all()


def test_committed_synthetic_dataset_is_labelled() -> None:
    fixture = pd.read_csv(Path("data/sample/synthetic_trades.csv"))
    assert fixture["is_synthetic"].eq(True).all()


def test_ebp_mapping_preserves_issuance_row_and_expands_tokens() -> None:
    source = pd.DataFrame([{"ISIN": "IN0000000001, IN0000000002", "source_filename": "fixture.csv", "source_row_number": 2, "source_file_sha256": "abc"}])
    mapped = ebp_isin_mapping(source, "fixture")
    assert mapped["isin"].tolist() == ["IN0000000001", "IN0000000002"]
    assert mapped["issuance_source_row_number"].tolist() == [2, 2]
