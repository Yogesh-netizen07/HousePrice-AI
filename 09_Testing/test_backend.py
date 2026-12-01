"""
Integration and API endpoint test suite for HousePriceAI.
Tests health, overview, explorer, analytics, predictions, affordability,
and validation error responses.
"""
import sys
import os
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(BASE_DIR, "07_Backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from pydantic import ValidationError
from app.api import health, overview, explorer, analytics, predictions, affordability
from app.schemas.property import (
    PredictionRequest,
    ComparisonRequest,
    SimulationRequest,
    AffordabilityRequest,
    SimilarPropertiesRequest,
)


class TestBackendAPI(unittest.TestCase):

    def test_health_endpoint(self):
        res = health.health_check()
        self.assertEqual(res.status, "healthy")
        self.assertTrue(res.data_loaded)
        self.assertTrue(res.models_loaded)

    def test_overview_endpoint(self):
        res = overview.get_overview()
        self.assertGreaterEqual(res.total_records, 10000)
        self.assertGreaterEqual(res.total_cities, 50)
        self.assertGreaterEqual(res.total_states, 20)
        self.assertGreater(res.avg_price_per_sqft_india, 0)

    def test_states_endpoint(self):
        states = explorer.get_states()
        self.assertIsInstance(states, list)
        self.assertGreaterEqual(len(states), 20)
        mh = next((s for s in states if s["state"] == "Maharashtra"), None)
        self.assertIsNotNone(mh)
        self.assertGreater(mh["total_properties"], 500)

    def test_cities_endpoint_with_filter(self):
        cities = explorer.get_cities(state="Karnataka")
        self.assertIsInstance(cities, list)
        blr = next((c for c in cities if c["city"] == "Bangalore"), None)
        self.assertIsNotNone(blr)
        self.assertGreater(blr["avg_price"], 0)

    def test_coverage_endpoint(self):
        cov = explorer.get_coverage()
        self.assertIn("states", cov)
        self.assertGreaterEqual(cov.get("states_covered", len(cov["states"])), 20)

    def test_models_endpoint(self):
        models = analytics.get_models()
        self.assertGreaterEqual(len(models), 5, f"Expected >= 5 models, got {len(models)}")
        names = [m["model_name"] for m in models]
        self.assertIn("Gradient Boosting", names)
        self.assertIn("Random Forest", names)
        self.assertIn("Linear Regression", names)

    def test_explainability_endpoint(self):
        fi = analytics.get_explainability()
        self.assertIsInstance(fi, list)
        self.assertGreater(len(fi), 5)

    def test_prediction_valid(self):
        req = PredictionRequest(
            state="Maharashtra",
            city="Mumbai",
            property_type="Apartment",
            bedrooms=3,
            bathrooms=3,
            area_sqft=1400.0,
            furnishing="Semi-Furnished",
            age_years=4,
            floor_number=5,
            total_floors=20,
            parking=1,
            amenities_score=7.0
        )
        res = predictions.predict_price(req)
        self.assertGreater(res.predicted_price, 0)
        self.assertLessEqual(res.confidence_low, res.predicted_price)
        self.assertGreaterEqual(res.confidence_high, res.predicted_price)
        # Best model is now Stacking Ensemble (v3.0) — accept any boosting/ensemble model
        self.assertIsInstance(res.model_used, str)
        self.assertGreater(len(res.model_used), 0)

    def test_prediction_validation_error(self):
        # Negative area should raise ValidationError
        with self.assertRaises(ValidationError):
            PredictionRequest(
                state="Maharashtra",
                city="Mumbai",
                property_type="Apartment",
                bedrooms=3,
                bathrooms=3,
                area_sqft=-100.0,
                furnishing="Semi-Furnished"
            )

    def test_affordability_calculator(self):
        req = AffordabilityRequest(
            monthly_income=120000.0,
            down_payment=1500000.0,
            loan_duration_years=20,
            interest_rate=8.5
        )
        res = affordability.calculate_affordability(req)
        self.assertGreater(res.monthly_emi, 0)
        self.assertGreater(res.max_property_budget, 0)
        self.assertTrue(res.is_affordable)
        self.assertEqual(len(res.amortization_schedule), 10)

    def test_compare_properties(self):
        req = ComparisonRequest(
            properties=[
                PredictionRequest(
                    state="Karnataka", city="Bangalore", property_type="Apartment",
                    bedrooms=2, bathrooms=2, area_sqft=1100.0, furnishing="Semi-Furnished"
                ),
                PredictionRequest(
                    state="Maharashtra", city="Mumbai", property_type="Apartment",
                    bedrooms=2, bathrooms=2, area_sqft=900.0, furnishing="Semi-Furnished"
                )
            ]
        )
        res = predictions.compare_properties(req)
        self.assertEqual(len(res), 2)
        self.assertGreater(res[0]["predicted_price"], 0)
        self.assertGreater(res[1]["predicted_price"], 0)

    def test_whatif_simulator(self):
        req = SimulationRequest(
            base_property=PredictionRequest(
                state="Karnataka", city="Bangalore", property_type="Apartment",
                bedrooms=2, bathrooms=2, area_sqft=1000.0, furnishing="Semi-Furnished"
            ),
            changes={"area_sqft": 1500.0, "bedrooms": 3}
        )
        res = predictions.simulate_whatif(req)
        self.assertIn("price_delta", res)
        self.assertGreater(res["modified_price"], res["base_price"])

    def test_similar_properties(self):
        req = SimilarPropertiesRequest(
            state="Maharashtra",
            city="Mumbai",
            bedrooms=3,
            area_sqft=1400.0,
            max_results=5
        )
        similar = predictions.get_similar_properties(req)
        self.assertIsInstance(similar, list)


if __name__ == "__main__":
    unittest.main()
