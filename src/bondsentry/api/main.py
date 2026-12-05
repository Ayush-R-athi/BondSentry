from fastapi import FastAPI

from .routes import router

app = FastAPI(title="BondSentry", version="0.1.0", description="Synthetic-only fixed-income valuation research prototype. Real-data valuation is blocked.")
app.include_router(router)
