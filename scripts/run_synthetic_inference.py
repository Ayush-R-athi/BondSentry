"""Run the deterministic synthetic-only comparable-bond demonstration."""
from __future__ import annotations

from bondsentry.synthetic_inference_demo import run


if __name__ == "__main__":
    result = run()
    print("SYNTHETIC DEMONSTRATION — NOT REAL MARKET DATA")
    print(f"status={result.decision.status}; reasons={','.join(result.decision.reasons) or 'NONE'}")
    print(f"spread={result.estimated_spread:.8f}; price={result.final_price:.6f}")
    print(f"eligible={len(result.evidence['selected_peers'])}; rejected={len(result.evidence['rejected_peers'])}; n_eff={result.evidence['effective_peer_count']:.6f}")
    print(f"max_spread_sensitivity_bps={result.evidence['peer_sensitivity']['max_spread_sensitivity_bps']:.6f}; max_price_sensitivity={result.evidence['peer_sensitivity']['max_price_sensitivity']:.6f}")
