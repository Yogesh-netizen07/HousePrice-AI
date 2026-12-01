"""
Test suite for HousePriceAI Machine Learning models and inference engine.
"""
import os
import json
import pickle
import sys
import unittest
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(BASE_DIR, "07_Backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

MODELS_DIR    = os.path.join(BASE_DIR, "05_Model_Development", "models")
ARTIFACTS_DIR = os.path.join(BASE_DIR, "05_Model_Development", "models")


class TestMLModels(unittest.TestCase):

    def test_model_artifacts_exist(self):
        best_model_path = os.path.join(MODELS_DIR, "best_model.pkl")
        self.assertTrue(os.path.exists(best_model_path), "best_model.pkl must exist")

        comparison_path = os.path.join(ARTIFACTS_DIR, "model_comparison.json")
        self.assertTrue(os.path.exists(comparison_path), "model_comparison.json must exist")

        best_info_path = os.path.join(ARTIFACTS_DIR, "best_model.json")
        self.assertTrue(os.path.exists(best_info_path), "best_model.json must exist")

        fi_path = os.path.join(ARTIFACTS_DIR, "feature_importance.json")
        self.assertTrue(os.path.exists(fi_path), "feature_importance.json must exist")

    def test_all_five_models_saved(self):
        """Verify all core + advanced model pkl files exist (v3.0 has 8 models)."""
        expected_models = [
            "linear_regression.pkl",
            "decision_tree.pkl",
            "random_forest.pkl",
            "gradient_boosting.pkl",
            "hist_gradient_boosting.pkl",
        ]
        # Also check for advanced models added in v3.0
        v3_models = ["xgboost.pkl", "lightgbm.pkl", "stacking_ensemble.pkl"]
        for m in expected_models:
            path = os.path.join(MODELS_DIR, m)
            self.assertTrue(os.path.exists(path), f"Core model file '{m}' missing from artifacts")
        # At least one v3 advanced model should exist
        v3_found = [m for m in v3_models if os.path.exists(os.path.join(MODELS_DIR, m))]
        self.assertGreaterEqual(len(v3_found), 1, f"No v3.0 advanced models found in {MODELS_DIR}")

    def test_best_model_performance_threshold(self):
        best_info_path = os.path.join(ARTIFACTS_DIR, "best_model.json")
        with open(best_info_path, "r") as f:
            info = json.load(f)
        self.assertIn("r2", info)
        self.assertGreaterEqual(info["r2"], 0.70, f"Best model R² is {info['r2']}, expected >= 0.70")

    def test_model_prediction_inference(self):
        """Test inference via MLService which correctly builds engineered features."""
        # pyrefly: ignore[missing-import]
        from app.services.ml_service import MLService
        ml = MLService.get_instance()
        prop = {
            "state": "Maharashtra", "city": "Mumbai", "locality": "Bandra",
            "property_type": "Apartment", "bedrooms": 3, "bathrooms": 3,
            "area_sqft": 1500.0, "furnishing": "Semi-Furnished", "facing": "East",
            "age_years": 5, "floor_number": 7, "total_floors": 20,
            "parking": 1, "amenities_score": 7.5
        }
        result = ml.predict(prop)
        price = result["predicted_price"]
        self.assertIsInstance(price, float)
        # Mumbai 3BHK should be well above 10 Lakhs
        self.assertGreater(price, 1_000_000.0,
                           f"Predicted Mumbai 3BHK = ₹{price:,.0f} — expected > ₹10 Lakh")

    def test_feature_importance_validity(self):
        fi_path = os.path.join(ARTIFACTS_DIR, "feature_importance.json")
        with open(fi_path, "r") as f:
            fi = json.load(f)
        self.assertIsInstance(fi, list)
        self.assertGreater(len(fi), 5, "Feature importance must list multiple features")
        self.assertTrue(any(f["feature"] == "area_sqft" for f in fi), "area_sqft must be an important feature")


if __name__ == "__main__":
    unittest.main()
