"""Run synthetic-only split-conformal uncertainty experiment."""
from __future__ import annotations

from bondsentry.uncertainty.pipeline import run_synthetic_experiment


if __name__ == "__main__":
    experiment = run_synthetic_experiment()
    print("SYNTHETIC UNCERTAINTY EXPERIMENT — NOT REAL MARKET CALIBRATION.")
    print(f"calibration_samples={experiment.calibration_count}; evaluation_samples={experiment.evaluation_count}")
    for coverage, metrics in experiment.metrics.items():
        print(f"nominal={coverage:.0%}; empirical={metrics.empirical_coverage:.2%}; mean_width={metrics.mean_interval_width:.8f}; median_width={metrics.median_interval_width:.8f}; abstention_rate={metrics.abstention_percentage:.2%}")
    print("regime_90pct_coverage=" + ", ".join(f"{name}:{metric.empirical_coverage:.2%}" for name, metric in experiment.regime_metrics.items()))
    print(f"decision={experiment.decision.status}; reasons={','.join(experiment.decision.reasons) or 'NONE'}")
    print("Limitation: synthetic exchangeability does not establish real-market coverage; regime shift can degrade coverage.")
