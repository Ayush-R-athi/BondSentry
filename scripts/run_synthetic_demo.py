"""Run the deterministic, synthetic-only Phase C demonstration."""
from __future__ import annotations

from bondsentry.synthetic_demo import run_synthetic_demo


if __name__ == "__main__":
    result = run_synthetic_demo()
    print(result["label"])
    for name, value in result["bonds"].items():
        print(f"{name}: cashflows={len(value['cashflows'])}; dirty={value['dirty_price']:.6f}; accrued={value['accrued_interest']:.6f}; clean={value['clean_price']:.6f}")
