"""Emit a human-readable and JSON unified synthetic valuation report."""
from __future__ import annotations

import json
from dataclasses import asdict

from bondsentry.application.pipeline import run_default_pipeline


if __name__ == "__main__":
    result = run_default_pipeline()
    print("SYNTHETIC DEMONSTRATION — NOT REAL MARKET VALUATION.")
    print(f"status={result.decision.status}; fair_value={result.fair_value}; dirty_price={result.estimated_dirty_price}; clean_price={result.estimated_clean_price}; spread={result.estimated_spread}")
    print(json.dumps(asdict(result), default=str, indent=2, sort_keys=True))
