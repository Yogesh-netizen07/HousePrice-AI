"""Response models for HousePriceAI API."""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str
    data_loaded: bool
    models_loaded: bool


class PredictionResponse(BaseModel):
    predicted_price: float
    price_per_sqft: float
    confidence_low: float
    confidence_high: float
    similar_properties_count: int
    top_features: List[Dict[str, Any]]
    city_avg_price: Optional[float]
    city_median_price: Optional[float]
    value_assessment: str  # "Below Market", "At Market", "Above Market"
    model_used: str
    r2_score: float


class StateInfo(BaseModel):
    state: str
    total_properties: int
    avg_price: float
    median_price: float
    min_price: float
    max_price: float
    cities_count: int
    avg_price_per_sqft: float


class CityInfo(BaseModel):
    city: str
    state: str
    total_properties: int
    avg_price: float
    median_price: float
    min_price: float
    max_price: float
    avg_price_per_sqft: float
    avg_area_sqft: float
    popular_property_type: str


class OverviewResponse(BaseModel):
    total_records: int
    total_states: int
    total_cities: int
    avg_price_india: float
    median_price_india: float
    min_price_india: float
    max_price_india: float
    avg_price_per_sqft_india: float
    most_expensive_city: str
    most_affordable_city: str
    dataset_source: str
    last_updated: str


class ModelInfo(BaseModel):
    model_name: str
    mae: float
    mse: float
    rmse: float
    r2: float
    training_time: float
    is_best: bool


class AffordabilityResponse(BaseModel):
    monthly_emi: float
    total_interest: float
    total_repayment: float
    loan_amount: float
    affordability_ratio: float
    max_property_budget: float
    is_affordable: bool
    recommendation: str
    amortization_schedule: List[Dict[str, float]]
