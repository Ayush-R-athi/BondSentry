from __future__ import annotations

from datetime import date

from bondsentry.synthetic_inference_demo import synthetic_target
from bondsentry.synthetic_peers import synthetic_peer_universe

from .valuation_service import UnifiedConfiguration, run_unified_valuation


def run_default_pipeline():
    return run_unified_valuation(synthetic_target(), synthetic_peer_universe(), date(2026, 6, 15), UnifiedConfiguration())
