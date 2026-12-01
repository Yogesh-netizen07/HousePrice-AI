"""
Direct Router & Services Unit and Integration Tests.
Executes all endpoint handlers synchronously to verify input validation,
data transformation, business logic, and response generation.
"""
import sys
import os
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(BASE_DIR, "07_Backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.api import health, overview, explorer, analytics, predictions, affordability
from app.schemas.property import PredictionRequest, ComparisonRequest, SimulationRequest, AffordabilityRequest


class TestDirectEndpoints(unittest.TestCase):

    def test_health_handler(self):
        res = health.health_check()
        self.assertEqual(res.status, "healthy")
        self.assertTrue(res.data_loaded)
        self.assertTrue(res.models_loaded)

    def test_overview_handler(self):
        res = overview.get_overview()
        self.assertGreaterEqual(res.total_records, 10000)
        self.assertGreaterEqual(res.total_cities, 50)
        self.assertGreaterEqual(res.total_states, 20)
        self.assertGreater(res.median_price_india, 0)

    def test_states_and_cities_handlers(self):
        states = explorer.get_states()
        self.assertIsInstance(states, list)
        self.assertGreater(len(states), 0)

        # Cities for Maharashtra
        cities = explorer.get_cities(state="Maharashtra")
        self.assertIsInstance(cities, list)
        self.assertTrue(any((getattr(c, "city", None) or c.get("city")) == "Mumbai" for c in cities))

    def test_coverage_handler(self):
        cov = explorer.get_coverage()
        self.assertIn("states", cov)
        self.assertGreater(len(cov["states"]), 0)

    def test_models_and_explainability_handlers(self):
        models = analytics.get_models()
        self.assertGreaterEqual(len(models), 5, f"Expected >= 5 models, got {len(models)}")

        best = analytics.get_best_model()
        self.assertIn("model_name", best)

        shap_vals = analytics.get_explainability()
        self.assertIsInstance(shap_vals, list)
        self.assertGreater(len(shap_vals), 0)

    def test_predict_handler_valid(self):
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
        self.assertGreater(res.price_per_sqft, 0)

    def test_compare_handler(self):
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
        self.assertIn("predicted_price", res[0])
        self.assertIn("predicted_price", res[1])

    def test_affordability_handler(self):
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
        self.assertGreater(len(res.amortization_schedule), 0)

    def test_simulate_handler(self):
        req = SimulationRequest(
            base_property=PredictionRequest(
                state="Karnataka", city="Bangalore", property_type="Apartment",
                bedrooms=2, bathrooms=2, area_sqft=1000.0, furnishing="Semi-Furnished"
            ),
            changes={"area_sqft": 1500.0, "bedrooms": 3}
        )
        res = predictions.simulate_whatif(req)
        self.assertIn("price_delta", res)
        self.assertIn("base_prediction", res)
        self.assertIn("modified_prediction", res)


if __name__ == "__main__":
    unittest.main()
