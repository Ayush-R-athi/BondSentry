from __future__ import annotations

import json
from pathlib import Path


class AuditLedger:
    """Append-only JSONL ledger; every append opens in append mode only."""
    def __init__(self, path: Path) -> None: self.path = path
    def append(self, record: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True, default=str) + "\n")
