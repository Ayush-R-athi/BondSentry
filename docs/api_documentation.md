# API documentation

The FastAPI service is synthetic-only. `GET /docs` provides interactive OpenAPI documentation.

| Endpoint | Purpose |
|---|---|
| `GET /health` | Service health and synthetic-only status |
| `GET /v1/data/summary` | Public-safe synthetic data summary |
| `POST /v1/valuations` | Run a predefined synthetic scenario or validated synthetic target |
| `GET /v1/valuations/{id}` | Public valuation payload |
| `GET /v1/valuations/{id}/evidence` | Public-safe evidence without diagnostic candidates |
| `GET /v1/metrics` | Synthetic calibration/regime metrics |
| `GET /v1/scenarios` | Supported scenarios |
| `POST /v1/scenarios/run` | Run one supported synthetic scenario |

Requests with `is_synthetic=false` are rejected with `REAL_DATA_VALUATION_BLOCKED`. An abstained response always has null fair value, clean/dirty prices, and price interval. No API route exposes `diagnostic_candidate_not_for_use`, source files, paths, CCIL data, or secrets.
