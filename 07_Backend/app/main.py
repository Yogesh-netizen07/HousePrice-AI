"""
HousePriceAI FastAPI Application.
Intelligent Indian Real Estate Analytics and Price Prediction Platform.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import logging

from .api import health, overview, explorer, analytics, predictions, affordability
from .core.config import FRONTEND_DIR
from .services.data_service import DataService
from .services.ml_service import MLService

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing HousePriceAI services...")
    ds = DataService.get_instance()
    ml = MLService.get_instance()
    logger.info(f"Startup complete. Data loaded: {ds.is_loaded} ({ds.record_count} records), ML loaded: {ml.is_loaded}")
    yield


app = FastAPI(
    title="HousePriceAI",
    description="India's Intelligent Real Estate Analytics and Prediction Platform",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all API routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(overview.router, prefix="/api", tags=["Overview"])
app.include_router(explorer.router, prefix="/api", tags=["Explorer"])
app.include_router(analytics.router, prefix="/api", tags=["Analytics"])
app.include_router(predictions.router, prefix="/api", tags=["Predictions"])
app.include_router(affordability.router, prefix="/api", tags=["Affordability"])



# Mount static files directory
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_index():
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(
            str(index_file),
            headers={
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0",
            },
        )
    return {"message": "HousePriceAI API is running. Frontend index.html not found."}
