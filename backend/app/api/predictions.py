"""Prediction, comparison, and simulation endpoints."""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from ..schemas.property import (
    PredictionRequest,
    ComparisonRequest,
    SimulationRequest,
    SimilarPropertiesRequest,
)
from ..schemas.response import PredictionResponse
from ..services.ml_service import MLService
from ..services.data_service import DataService

router = APIRouter()


@router.post("/predict", response_model=PredictionResponse)
def predict_price(req: PredictionRequest):
    ml = MLService.get_instance()
    ds = DataService.get_instance()

    prop_dict = req.model_dump()
    try:
        pred_data = ml.predict(prop_dict)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Add city context from data service
    city_stats = ds.get_city_stats(state=req.state)
    matched_city = next((c for c in city_stats if str(c.get("city", "")).lower() == req.city.lower()), None)

    city_avg = matched_city["avg_price"] if matched_city else None
    city_median = matched_city["median_price"] if matched_city else None

    # Value assessment
    pred_price = pred_data["predicted_price"]
    if city_median:
        if pred_price < city_median * 0.85:
            assessment = "Below Market (Affordable for City)"
        elif pred_price > city_median * 1.15:
            assessment = "Above Market (Premium Segment)"
        else:
            assessment = "At Market Value"
    else:
        assessment = "Standard Market Value"

    # Similar properties count
    similar = ds.get_similar_properties(
        city=req.city,
        bedrooms=req.bedrooms,
        area_sqft=req.area_sqft,
        property_type=req.property_type,
        max_results=10
    )

    return PredictionResponse(
        predicted_price=pred_price,
        price_per_sqft=pred_data["price_per_sqft"],
        confidence_low=pred_data["confidence_low"],
        confidence_high=pred_data["confidence_high"],
        similar_properties_count=len(similar),
        top_features=pred_data.get("top_features", []),
        city_avg_price=city_avg,
        city_median_price=city_median,
        value_assessment=assessment,
        model_used=pred_data.get("model_used", "Gradient Boosting"),
        r2_score=pred_data.get("r2_score", 0.818)
    )


@router.post("/compare")
def compare_properties(req: ComparisonRequest) -> List[Dict[str, Any]]:
    ml = MLService.get_instance()
    props = [p.model_dump() for p in req.properties]
    try:
        return ml.compare_properties(props)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/simulate")
def simulate_whatif(req: SimulationRequest) -> Dict[str, Any]:
    ml = MLService.get_instance()
    base_dict = req.base_property.model_dump()
    try:
        return ml.simulate_whatif(base_dict, req.changes)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/similar-properties")
def get_similar_properties(req: SimilarPropertiesRequest) -> List[Dict[str, Any]]:
    ds = DataService.get_instance()
    return ds.get_similar_properties(
        city=req.city,
        bedrooms=req.bedrooms,
        area_sqft=req.area_sqft,
        property_type=req.property_type,
        max_results=req.max_results
    )
