"""State and City Explorer endpoints for HousePriceAI."""
from fastapi import APIRouter, Query
from typing import Optional, List, Dict, Any
from ..services.data_service import DataService
from ..schemas.response import StateInfo, CityInfo

router = APIRouter()


@router.get("/states", response_model=List[StateInfo])
def get_states():
    ds = DataService.get_instance()
    return ds.get_state_stats()


@router.get("/cities", response_model=List[CityInfo])
def get_cities(state: Optional[str] = Query(None, description="Filter cities by state")):
    ds = DataService.get_instance()
    return ds.get_city_stats(state=state)


@router.get("/coverage")
def get_coverage() -> Dict[str, Any]:
    ds = DataService.get_instance()
    return ds.get_coverage_report()
