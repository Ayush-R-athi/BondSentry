# Synthetic software performance benchmarks

**SYNTHETIC SOFTWARE PERFORMANCE BENCHMARKS.** These measure local software execution, not real-market valuation accuracy or prediction performance.

- Warm-up iterations: 5
- Measured iterations per operation: 30
- System: `Windows-11-10.0.26300-SP0`
- Python: `3.12.4`
- Logical CPU count: `20`
- RAM: `15.72 GiB`
- Synthetic peers: 16; synthetic trade-fixture rows: 2
- Peak memory is Python allocation peak from `tracemalloc`, not process RSS.

| Operation | p50 ms | p95 ms | p99 ms | Throughput/s | Python peak KiB |
|---|---:|---:|---:|---:|---:|
| NSS curve evaluation | 0.088 | 0.112 | 0.139 | 10866.0 | 2.8 |
| Bond cash-flow generation | 0.184 | 0.244 | 0.351 | 5134.3 | 11.7 |
| Comparable peer discovery | 0.078 | 0.084 | 0.089 | 12716.2 | 7.4 |
| Weighted spread estimation | 0.026 | 0.029 | 0.034 | 37355.2 | 4.7 |
| Leave-one-peer-out sensitivity | 10.429 | 12.581 | 23.637 | 90.3 | 109.0 |
| Conformal interval calculation | 0.004 | 0.005 | 0.007 | 217706.8 | 0.5 |
| Full synthetic valuation pipeline | 27.884 | 30.829 | 30.911 | 35.6 | 402.9 |
| API health request (in-process ASGI) | 7.154 | 9.441 | 10.108 | 136.3 | 171.3 |

## Dependencies

- `duckdb`: `1.5.6`
- `fastapi`: `0.165.1`
- `numpy`: `2.5.5`
- `pandas`: `2.3.3`
- `plotly`: `6.9.0`
- `scipy`: `1.18.1`
- `streamlit`: `1.68.0`

API latency uses FastAPI's in-process ASGI test client. It does not include TCP/network latency.
