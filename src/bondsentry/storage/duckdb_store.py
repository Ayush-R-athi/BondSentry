"""Optional local DuckDB registration; never writes incoming source files."""
from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd


def write_local_table(database_path: Path, table_name: str, frame: pd.DataFrame) -> None:
    """Write an explicitly requested local analytical copy outside `data/incoming`."""
    with duckdb.connect(str(database_path)) as connection:
        connection.register("source_frame", frame)
        connection.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM source_frame")
