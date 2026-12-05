"""Phase B CLI: reads originals and writes private aggregate diagnostics only."""
from __future__ import annotations

from pathlib import Path

from .readers import read_incoming
from .reports import generate_private_reports


def main() -> None:
    root = Path.cwd()
    sources = read_incoming(root / "data" / "incoming")
    generate_private_reports(sources, root / "reports" / "private")
    print("Generated Phase B private ingestion/linkage reports; incoming sources were read only.")


if __name__ == "__main__":
    main()
