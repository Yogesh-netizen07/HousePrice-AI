"""
Comprehensive Sandbox & Regression Test Suite for HousePriceAI.
Tests BHK pricing calibration, city tier constraints, model accuracy metrics,
outlier handling, explainability features, and edge case validations.
"""

import os
import sys
import json
import pickle
import unittest
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(BASE_DIR, "07_Backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.services.data_service import DataService
from app.services.ml_service import MLService
from app.services.analytics_service import AnalyticsService
from app.schemas.property import (
    PredictionRequest,
    ComparisonRequest,
    SimulationRequest,
    AffordabilityRequest,
)
from app.api import predictions, affordability, explorer, analytics


class TestSandboxExtendedSuite(unittest.TestCase):
    """Extended rigorous sandbox test cases verifying mathematical and business logic."""

    @classmethod
    def setUpClass(cls):
        cls.ds = DataService.get_instance()
        cls.ml = MLService.get_instance()
        cls.df = cls.ds.get_all_data()

    def test_bhk_price_monotonicity(self):
        """Verify higher BHK configurations generally yield higher average property prices."""
        df = self.df.dropna(subset=["bedrooms", "price"])
        avg_by_bhk = df.groupby("bedrooms")["price"].mean()
        # 3 BHK should average higher than 1 BHK across the national dataset
        self.assertGreater(avg_by_bhk.loc[3], avg_by_bhk.loc[1])
        # 4 BHK should average higher than 2 BHK
        self.assertGreater(avg_by_bhk.loc[4], avg_by_bhk.loc[2])

    def test_all_36_administrative_regions_present(self):
        """Verify all 28 States and 8 Union Territories are present in dataset."""
        states_in_data = set(self.df["state"].unique())
        self.assertEqual(len(states_in_data), 36, f"Expected 36 States & UTs, found {len(states_in_data)}")
        
        # Verify key sample regions from all corners of India
        critical_entities = [
            "Delhi", "Maharashtra", "Karnataka", "Tamil Nadu", "West Bengal",
            "Assam", "Goa", "Jammu and Kashmir", "Ladakh", "Puducherry",
            "Andaman and Nicobar Islands", "Lakshadweep", "Arunachal Pradesh"
        ]
        for ent in critical_entities:
            self.assertIn(ent, states_in_data, f"Critical administrative region '{ent}' missing!")

    def test_city_count_exceeds_threshold(self):
        """Verify at least 150 unique urban centers / cities are covered."""
        city_count = self.df["city"].nunique()
        self.assertGreaterEqual(city_count, 150, f"Expected >= 150 cities, found {city_count}")

    def test_model_comparison_contains_accuracy_percentage(self):
        """Verify model comparison output includes the accuracy percentage metric for all models."""
        models = self.ml.get_model_info()
        self.assertIsInstance(models, list)
        self.assertGreaterEqual(len(models), 5, f"Expected >= 5 models, got {len(models)}")
        for m in models:
            self.assertIn("accuracy_pct", m, f"Model '{m.get('model_name')}' missing accuracy_pct")
            self.assertGreater(m["accuracy_pct"], 50.0,
                               f"Accuracy percentage should be reasonably high (>50%): {m}")
            self.assertLessEqual(m["accuracy_pct"], 100.0,
                                 f"Accuracy percentage must be <= 100%: {m}")

    def test_best_model_accuracy_above_target(self):
        """Verify best model achieves >= 85% accuracy after v3.0 improvements."""
        models = self.ml.get_model_info()
        best = max(models, key=lambda m: m.get("accuracy_pct", 0))
        self.assertGreaterEqual(
            best["accuracy_pct"], 85.0,
            f"Best model accuracy {best['accuracy_pct']:.1f}% is below 85% target. "
            f"Model: {best['model_name']}"
        )

    def test_model_roster_includes_advanced_models(self):
        """Verify advanced models (XGBoost / LightGBM / Stacking) are present post v3.0 training."""
        models = self.ml.get_model_info()
        model_names = [m.get("model_name", "") for m in models]
        advanced = ["XGBoost", "LightGBM", "Stacking Ensemble"]
        found = [a for a in advanced if any(a in n for n in model_names)]
        self.assertGreaterEqual(len(found), 2,
                                f"Expected >= 2 advanced models, found: {found}. All: {model_names}")

    def test_prediction_accuracy_for_bhk_and_location(self):
        """Test that model inference returns well-calibrated, realistic predictions for various BHKs."""
        test_cases = [
            {"state": "Maharashtra", "city": "Mumbai", "bhk": 1, "area": 550, "min_price": 5000000, "max_price": 35000000},
            {"state": "Maharashtra", "city": "Mumbai", "bhk": 3, "area": 1600, "min_price": 15000000, "max_price": 95000000},
            {"state": "Karnataka", "city": "Bangalore", "bhk": 2, "area": 1100, "min_price": 4000000, "max_price": 25000000},
            {"state": "Delhi", "city": "Delhi", "bhk": 3, "area": 1500, "min_price": 8000000, "max_price": 50000000},
            {"state": "Assam", "city": "Guwahati", "bhk": 2, "area": 1000, "min_price": 2000000, "max_price": 9000000},
        ]
        for tc in test_cases:
            req = PredictionRequest(
                state=tc["state"],
                city=tc["city"],
                property_type="Apartment",
                bedrooms=tc["bhk"],
                bathrooms=tc["bhk"],
                area_sqft=tc["area"],
                furnishing="Semi-Furnished",
                age_years=3,
                floor_number=4,
                total_floors=15,
                parking=1,
                amenities_score=7.0
            )
            res = predictions.predict_price(req)
            self.assertGreater(res.predicted_price, tc["min_price"],
                               f"Predicted price {res.predicted_price} too low for {tc['city']} {tc['bhk']}BHK")
            self.assertLess(res.predicted_price, tc["max_price"],
                            f"Predicted price {res.predicted_price} too high for {tc['city']} {tc['bhk']}BHK")

    def test_whatif_simulator_responsiveness(self):
        """Verify what-if simulation calculates expected delta when changing attributes."""
        req = SimulationRequest(
            base_property=PredictionRequest(
                state="Karnataka",
                city="Bangalore",
                property_type="Apartment",
                bedrooms=2,
                bathrooms=2,
                area_sqft=1000,
                furnishing="Unfurnished",
                age_years=8,
                floor_number=2,
                total_floors=10,
                parking=1,
                amenities_score=5.0
            ),
            changes={
                "area_sqft": 1500,
                "bedrooms": 3,
                "furnishing": "Furnished",
                "amenities_score": 9.0
            }
        )
        res = predictions.simulate_whatif(req)
        self.assertGreater(res["modified_price"], res["base_price"],
                           "Upgrading area, BHK, furnishing, and amenities should increase price")
        self.assertGreater(res["price_delta"], 0)
        self.assertGreater(res["price_delta_pct"], 0)

    def test_affordability_tier_classification(self):
        """Verify affordability calculator classifies properties appropriately based on income."""
        # High income vs moderate price
        req_affordable = AffordabilityRequest(
            monthly_income=250000,   # 2.5 Lakhs / month
            property_price=6000000,  # 60 Lakhs
            down_payment=1500000,
            loan_duration_years=20,
            interest_rate=8.5,
        )
        res_aff = affordability.calculate_affordability(req_affordable)
        self.assertTrue(res_aff.is_affordable)
        self.assertLessEqual(res_aff.affordability_ratio, 40.0)

        # Low income vs high price
        req_unaffordable = AffordabilityRequest(
            monthly_income=50000,    # 50,000 / month
            property_price=25000000, # 2.5 Crores
            down_payment=500000,
            loan_duration_years=20,
            interest_rate=8.5,
        )
        res_unaff = affordability.calculate_affordability(req_unaffordable)
        self.assertFalse(res_unaff.is_affordable)
        self.assertGreater(res_unaff.affordability_ratio, 50.0)

    def test_property_comparison_endpoint(self):
        """Verify property comparison accurately computes differences between two targets."""
        req = ComparisonRequest(
            properties=[
                PredictionRequest(
                    state="Maharashtra", city="Mumbai", property_type="Apartment",
                    bedrooms=2, bathrooms=2, area_sqft=900, furnishing="Furnished",
                    age_years=2, floor_number=10, total_floors=25, parking=1, amenities_score=8.0
                ),
                PredictionRequest(
                    state="Maharashtra", city="Pune", property_type="Apartment",
                    bedrooms=2, bathrooms=2, area_sqft=900, furnishing="Furnished",
                    age_years=2, floor_number=5, total_floors=12, parking=1, amenities_score=7.0
                )
            ]
        )
        res = predictions.compare_properties(req)
        self.assertEqual(len(res), 2)
        # Mumbai should be priced higher than Pune for equivalent sqft
        self.assertGreater(res[0]["predicted_price"], res[1]["predicted_price"])
        self.assertGreater(res[0]["price_per_sqft"], res[1]["price_per_sqft"])

    def test_city_heatmap_structure(self):
        """Verify city heatmap data has valid lat/lon or city prices."""
        heatmap_data = analytics.get_heatmap()
        self.assertIn("cities", heatmap_data)
        self.assertIn("avg_prices", heatmap_data)
        self.assertGreater(len(heatmap_data["cities"]), 100)


if __name__ == "__main__":
    unittest.main()
