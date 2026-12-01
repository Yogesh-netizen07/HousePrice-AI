"""Pydantic schemas for property-related requests and responses."""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from enum import Enum


class PropertyType(str, Enum):
    apartment = "Apartment"
    villa = "Villa"
    independent_house = "Independent House"
    builder_floor = "Builder Floor"
    penthouse = "Penthouse"


class FurnishingType(str, Enum):
    furnished = "Furnished"
    semi_furnished = "Semi-Furnished"
    unfurnished = "Unfurnished"


class FacingType(str, Enum):
    east = "East"
    west = "West"
    north = "North"
    south = "South"
    north_east = "North-East"
    north_west = "North-West"
    south_east = "South-East"
    south_west = "South-West"


class PredictionRequest(BaseModel):
    state: str = Field(..., description="Indian state name")
    city: str = Field(..., description="City name")
    locality: Optional[str] = Field(None, description="Locality/neighborhood")
    property_type: str = Field(default="Apartment", description="Type of property")
    bedrooms: int = Field(..., ge=1, le=10, description="Number of bedrooms")
    bathrooms: int = Field(..., ge=1, le=10, description="Number of bathrooms")
    area_sqft: float = Field(..., gt=0, le=100000, description="Area in square feet")
    furnishing: str = Field(default="Semi-Furnished", description="Furnishing status")
    age_years: int = Field(default=5, ge=0, le=50, description="Property age in years")
    floor_number: Optional[int] = Field(default=1, ge=0, le=100)
    total_floors: Optional[int] = Field(default=5, ge=1, le=100)
    parking: Optional[int] = Field(default=1, ge=0, le=5)
    amenities_score: Optional[float] = Field(default=5.0, ge=1.0, le=10.0)
    facing: Optional[str] = Field(default="East")

    @field_validator('bathrooms')
    @classmethod
    def bathrooms_reasonable(cls, v, info):
        if hasattr(info, 'data') and 'bedrooms' in info.data:
            if v > info.data['bedrooms'] + 2:
                raise ValueError('Bathrooms cannot exceed bedrooms + 2')
        return v


class ComparisonRequest(BaseModel):
    properties: List[PredictionRequest] = Field(..., min_length=2, max_length=5)


class AffordabilityRequest(BaseModel):
    monthly_income: float = Field(..., gt=0, description="Monthly income in INR")
    down_payment: float = Field(..., ge=0, description="Down payment in INR")
    loan_duration_years: int = Field(..., ge=1, le=30, description="Loan duration in years")
    interest_rate: float = Field(..., gt=0, le=30, description="Annual interest rate %")
    property_price: Optional[float] = Field(None, description="Property price if known")


class SimulationRequest(BaseModel):
    base_property: PredictionRequest
    changes: Dict[str, Any] = Field(..., description="Changes to simulate")


class SimilarPropertiesRequest(BaseModel):
    state: str
    city: str
    bedrooms: int
    area_sqft: float
    property_type: Optional[str] = "Apartment"
    max_results: int = Field(default=10, ge=1, le=50)
