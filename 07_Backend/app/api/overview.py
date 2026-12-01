"""Overview endpoint for HousePriceAI."""
from fastapi import APIRouter
from ..services.data_service import DataService
from ..schemas.response import OverviewResponse

router = APIRouter()


@router.get("/overview", response_model=OverviewResponse)
def get_overview():
    ds = DataService.get_instance()
    stats = ds.get_overview_stats()
    return OverviewResponse(**stats)
