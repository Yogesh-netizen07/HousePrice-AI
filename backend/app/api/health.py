"""Health check endpoint for HousePriceAI."""
from fastapi import APIRouter
from datetime import datetime
from ..services.data_service import DataService
from ..services.ml_service import MLService
from ..schemas.response import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    ds = DataService.get_instance()
    ml = MLService.get_instance()
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now().isoformat(),
        data_loaded=ds.is_loaded,
        models_loaded=ml.is_loaded
    )
