# UI architecture

`Streamlit dashboard → FastAPI API → Unified Valuation Service → existing financial, peer, uncertainty, decision, and evidence modules`.

The dashboard uses HTTP with timeout/error handling and consumes only public valuation and redacted evidence payloads. The API uses `public_payload` for valuation output and removes diagnostic-only candidates from the evidence endpoint. This ensures a future UI cannot accidentally reimplement business logic or expose abstained candidate values.
