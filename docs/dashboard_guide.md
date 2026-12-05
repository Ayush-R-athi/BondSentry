# Dashboard guide

Start the API first, then launch Streamlit. The dashboard calls FastAPI over the configurable localhost URL; it does not run valuation mathematics directly.

1. **Valuation workspace**: decision, public prices, spread, and safe JSON download.
2. **Comparable evidence**: API-provided selected/rejected peers and weight distribution.
3. **Uncertainty & stability**: synthetic conformal interval, sensitivity, and regime coverage.
4. **Monitoring & audit**: evidence/retrospective health, model/configuration, and audit reference.

An `ABSTAIN` result displays no candidate price. Every page is labelled synthetic and non-market.
