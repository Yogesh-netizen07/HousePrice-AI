"""
HousePriceAI - PredictionEngine
Loads the best trained model and provides prediction, comparison, and what-if APIs.
"""

import os
import json
import pickle
import warnings
import numpy as np
import pandas as pd
from datetime import datetime

warnings.filterwarnings("ignore")

BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR  = os.path.join(BASE_DIR, "05_Model_Development", "models")
ARTIFACTS   = os.path.join(BASE_DIR, "05_Model_Development", "models")

TREE_MODELS = {
    "Random Forest", "Decision Tree",
    "Gradient Boosting", "Hist Gradient Boosting",
}


class PredictionEngine:
    """High-level prediction API for HousePriceAI."""

    def __init__(self):
        self._model         = None
        self._model_info    = None
        self._model_comparison = []
        self._feature_importance = []
        self._load()

    # ──────────────────────── Initialisation ───────────────────────── #

    def _load(self):
        """Load best model, feature importance, and model comparison."""
        # Best model pipeline
        best_pkl = os.path.join(MODELS_DIR, "best_model.pkl")
        if not os.path.exists(best_pkl):
            raise FileNotFoundError(
                f"best_model.pkl not found at {best_pkl}. Run train_models.py first."
            )
        with open(best_pkl, "rb") as f:
            self._model = pickle.load(f)

        # Best model info
        best_json = os.path.join(ARTIFACTS, "best_model.json")
        if os.path.exists(best_json):
            with open(best_json) as f:
                self._model_info = json.load(f)

        # Model comparison
        comp_json = os.path.join(ARTIFACTS, "model_comparison.json")
        if os.path.exists(comp_json):
            with open(comp_json) as f:
                self._model_comparison = json.load(f)

        # Feature importance
        fi_json = os.path.join(ARTIFACTS, "feature_importance.json")
        if os.path.exists(fi_json):
            with open(fi_json) as f:
                self._feature_importance = json.load(f)

    # ───────────────────────── Prediction ──────────────────────────── #

    def predict(self, property_dict: dict) -> dict:
        """
        Predict price for a single property.

        Parameters
        ----------
        property_dict : dict
            Keys matching training features (e.g. area_sqft, bedrooms, state, …).

        Returns
        -------
        dict with keys:
            predicted_price, price_per_sqft, confidence_low, confidence_high,
            similar_count, top_features, model_used, r2_score
        """
        df  = pd.DataFrame([property_dict])
        raw = self._model.predict(df)[0]
        predicted_price = float(np.maximum(raw, 0))

        area = float(property_dict.get("area_sqft", 1) or 1)
        ppsf = round(predicted_price / area, 2)

        # Confidence interval – ±20% (simple conformal / tree-model heuristic)
        margin = predicted_price * 0.20
        model_name = (self._model_info or {}).get("model_name", "Unknown")
        r2         = (self._model_info or {}).get("r2", None)

        return {
            "predicted_price":  round(predicted_price, 2),
            "price_per_sqft":   ppsf,
            "confidence_low":   round(predicted_price - margin, 2),
            "confidence_high":  round(predicted_price + margin, 2),
            "similar_count":    None,   # would need a similarity index
            "top_features":     self._feature_importance[:5],
            "model_used":       model_name,
            "r2_score":         r2,
        }

    # ─────────────────────── Comparison ────────────────────────────── #

    def compare_properties(self, properties: list) -> dict:
        """
        Compare multiple properties.

        Parameters
        ----------
        properties : list of dict
            Each dict is a property configuration.

        Returns
        -------
        dict with keys:
            predictions  – list of predict() results
            best_value   – index of property with highest predicted price
            cheapest     – index with lowest predicted price
            price_range  – (min, max)
        """
        predictions = [self.predict(p) for p in properties]
        prices      = [r["predicted_price"] for r in predictions]
        return {
            "predictions": predictions,
            "best_value":  int(np.argmax(prices)),
            "cheapest":    int(np.argmin(prices)),
            "price_range": (round(min(prices), 2), round(max(prices), 2)),
        }

    # ──────────────────────── What-If ───────────────────────────────── #

    def simulate_whatif(self, base_config: dict, changes: dict) -> dict:
        """
        Simulate what-if changes to a property.

        Parameters
        ----------
        base_config : dict   – baseline property configuration
        changes     : dict   – keys to change and their new values

        Returns
        -------
        dict with before / after predictions and price delta.
        """
        before_pred = self.predict(base_config)

        modified = {**base_config, **changes}
        after_pred = self.predict(modified)

        delta = after_pred["predicted_price"] - before_pred["predicted_price"]
        return {
            "before":       before_pred,
            "after":        after_pred,
            "changes":      changes,
            "price_delta":  round(delta, 2),
            "pct_change":   round(delta / max(before_pred["predicted_price"], 1) * 100, 2),
        }

    # ─────────────────────── Meta ───────────────────────────────────── #

    def get_feature_importance(self) -> list:
        """Return feature importance list (sorted descending)."""
        return self._feature_importance

    def get_model_info(self) -> list:
        """Return model comparison list."""
        return self._model_comparison


# ─────────────────────── Quick smoke-test ─────────────────────── #

if __name__ == "__main__":
    engine = PredictionEngine()

    sample = {
        "area_sqft":      1200,
        "bedrooms":       3,
        "bathrooms":      2,
        "age_years":      5,
        "floor_number":   4,
        "total_floors":   10,
        "parking":        1,
        "amenities_score": 7.0,
        "state":          "Karnataka",
        "city":           "Bangalore",
        "property_type":  "Apartment",
        "furnishing":     "Semi-Furnished",
        "facing":         "East",
    }

    result = engine.predict(sample)
    print("\n[Prediction Test]")
    for k, v in result.items():
        print(f"  {k:<22}: {v}")

    print("\n[What-If: add 1 bedroom]")
    wi = engine.simulate_whatif(sample, {"bedrooms": 4, "area_sqft": 1500})
    print(f"  Before : ₹{wi['before']['predicted_price']:,.0f}")
    print(f"  After  : ₹{wi['after']['predicted_price']:,.0f}")
    print(f"  Delta  : ₹{wi['price_delta']:,.0f} ({wi['pct_change']:.1f}%)")

    print("\n[Feature Importance – Top 5]")
    for item in engine.get_feature_importance()[:5]:
        print(f"  {item['feature']:<35} {item['importance']:.4f}  ({item['direction']})")
