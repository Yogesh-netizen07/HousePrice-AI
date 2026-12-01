"""Analytics, models, and explainability endpoints."""
from fastapi import APIRouter, Query
from typing import Optional, Dict, Any, List
from ..services.data_service import DataService
from ..services.ml_service import MLService
from ..services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/analytics")
def get_analytics(
    state: Optional[str] = Query(None, description="State filter"),
    city: Optional[str] = Query(None, description="City filter")
) -> Dict[str, Any]:
    ds = DataService.get_instance()
    return ds.get_analytics(state=state, city=city)


@router.get("/models")
def get_models() -> List[Dict[str, Any]]:
    ml = MLService.get_instance()
    return ml.get_model_info()


@router.get("/best-model")
def get_best_model() -> Dict[str, Any]:
    ml = MLService.get_instance()
    return ml.get_best_model_info()


@router.get("/explainability")
def get_explainability() -> List[Dict[str, Any]]:
    ml = MLService.get_instance()
    return ml.get_feature_importance()


@router.get("/heatmap")
def get_heatmap() -> Dict[str, Any]:
    ds = DataService.get_instance()
    df = ds.get_all_data()
    return AnalyticsService.compute_city_heatmap(df)


@router.get("/affordability-distribution")
def get_affordability_distribution() -> Dict[str, Any]:
    ds = DataService.get_instance()
    df = ds.get_all_data()
    return AnalyticsService.compute_affordability_distribution(df)
