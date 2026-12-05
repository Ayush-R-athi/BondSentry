"""Independent seeded episodes for calibration experiments; no real inputs."""
from __future__ import annotations

import random

from .calibration import CalibrationEpisode


def generate_episodes(count: int, seed: int, regime: str = "stable") -> tuple[CalibrationEpisode, ...]:
    if count < 0: raise ValueError("count must be non-negative")
    rng = random.Random(seed)
    regime_scale = {"stable": 0.0015, "volatile": 0.0045, "heavy_tail": 0.002, "shift": 0.0015, "stale": 0.003, "sparse": 0.004}[regime]
    rows = []
    for index in range(count):
        peer_count = rng.randint(2, 12) if regime != "sparse" else rng.randint(0, 2)
        effective = max(0.0, peer_count - rng.random() * 1.5)
        status = "ELIGIBLE" if peer_count >= 2 else "ABSTAIN"
        base = 0.012 + rng.gauss(0, 0.002)
        shift = 0.006 if regime == "shift" else 0.0
        noise = rng.gauss(0, regime_scale)
        if regime == "heavy_tail" and rng.random() < 0.12: noise += rng.choice((-1, 1)) * rng.uniform(0.006, 0.02)
        true = base + shift + noise
        predicted = base + (0.001 if regime == "stale" else 0.0) + rng.gauss(0, regime_scale * 0.45)
        rows.append(CalibrationEpisode(f"{regime}-{seed}-{index}", f"synthetic-target-{index}", true, predicted, peer_count, effective, "HIGH" if index % 2 else "LOW", regime, status, True))
    return tuple(rows)
