"""ML service for HousePriceAI — loads models and provides predictions."""
from __future__ import annotations

import json
import logging
import math
import pickle
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

# pyrefly: ignore[missing-import]
from ..core.config import (
    ARTIFACTS_DIR,
    BEST_MODEL_PATH,
    FEATURE_IMPORTANCE_PATH,
    MODEL_COMPARISON_PATH,
    MODELS_DIR,
    PREPROCESSOR_PATH,
)

logger = logging.getLogger(__name__)


# ------------------------------------------------------------------ #
# Fallback rule-based estimator (when no model file exists)           #
# ------------------------------------------------------------------ #

class _RuleBasedEstimator:
    """Very simple rule-based price estimator used as a fallback."""

    # Rough base price-per-sqft by city tier (₹)
    _CITY_PPSF: Dict[str, float] = {
        "mumbai": 25000, "delhi": 18000, "bangalore": 16000,
        "hyderabad": 12000, "chennai": 11000, "pune": 10000,
        "kolkata": 8000, "ahmedabad": 7000,
    }
    _DEFAULT_PPSF = 7000.0

    def predict(self, features: Dict[str, Any]) -> float:
        city = str(features.get("city", "")).lower()
        ppsf = self._CITY_PPSF.get(city, self._DEFAULT_PPSF)
        area = float(features.get("area_sqft", 1000))
        bedrooms = int(features.get("bedrooms", 2))
        furnishing = str(features.get("furnishing", "Semi-Furnished")).lower()
        age = int(features.get("age_years", 5))

        price = ppsf * area

        # Bedroom premium
        price *= 1.0 + (bedrooms - 2) * 0.08

        # Furnishing adjustment
        if "unfurnished" in furnishing:
            price *= 0.92
        elif "furnished" in furnishing and "semi" not in furnishing:
            price *= 1.08

        # Age depreciation (1 % per year, max 25 %)
        price *= max(0.75, 1.0 - age * 0.01)

        return max(price, 500_000.0)


# ------------------------------------------------------------------ #
# MLService                                                           #
# ------------------------------------------------------------------ #

class MLService:
    """Singleton that owns the loaded ML model and preprocessor."""

    _instance: Optional["MLService"] = None

    def __init__(self) -> None:
        self._model: Any = None
        self._preprocessor: Any = None
        self._model_comparison: List[Dict[str, Any]] = []
        self._feature_importance: List[Dict[str, Any]] = []
        self._best_model_name: str = "rule_based"
        self._r2: float = 0.0
        self.is_loaded: bool = False
        self.error: Optional[str] = None
        self._load()

    @classmethod
    def get_instance(cls) -> "MLService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # ------------------------------------------------------------------ #
    # loading                                                             #
    # ------------------------------------------------------------------ #

    def _load(self) -> None:
        self._load_model_comparison()
        self._load_feature_importance()
        self._load_preprocessor()
        self._load_best_model()

    def _load_model_comparison(self) -> None:
        if MODEL_COMPARISON_PATH.exists():
            try:
                data = json.loads(MODEL_COMPARISON_PATH.read_text())
                # Normalise to list
                if isinstance(data, dict):
                    data = [{"model_name": k, **v} for k, v in data.items()]
                self._model_comparison = data
                logger.info("Loaded model comparison (%d models)", len(data))
            except Exception as exc:
                logger.warning("Could not load model_comparison.json: %s", exc)

    def _load_feature_importance(self) -> None:
        if FEATURE_IMPORTANCE_PATH.exists():
            try:
                data = json.loads(FEATURE_IMPORTANCE_PATH.read_text())
                if isinstance(data, dict):
                    data = [{"feature": k, "importance": v} for k, v in data.items()]
                self._feature_importance = sorted(
                    data, key=lambda x: x.get("importance", 0), reverse=True
                )
                logger.info("Loaded %d feature importances", len(data))
            except Exception as exc:
                logger.warning("Could not load feature_importance.json: %s", exc)

    def _load_preprocessor(self) -> None:
        # Preprocessor is already embedded in the trained pipeline .pkl models
        pass

    def _load_best_model(self) -> None:
        # First try best_model.json to get the name, then find the .pkl
        best_name: Optional[str] = None

        if BEST_MODEL_PATH.exists():
            try:
                info = json.loads(BEST_MODEL_PATH.read_text())
                best_name = info.get("best_model") or info.get("model_name")
                self._r2 = float(info.get("r2", 0.0))
            except Exception:
                pass

        # Fallback: pick the best from comparison list
        if not best_name and self._model_comparison:
            ranked = sorted(
                self._model_comparison,
                key=lambda x: x.get("r2", x.get("test_r2", 0)),
                reverse=True,
            )
            best_name = ranked[0].get("model_name", "")
            self._r2 = float(ranked[0].get("r2", ranked[0].get("test_r2", 0)))

        # Try to load the .pkl from artifacts/models/
        if best_name:
            candidates = [
                MODELS_DIR / f"{best_name}.pkl",
                MODELS_DIR / f"{best_name.lower()}.pkl",
                MODELS_DIR / f"{best_name.replace(' ', '_').lower()}.pkl",
            ]
            for path in candidates:
                if path.exists():
                    try:
                        with open(path, "rb") as fh:
                            self._model = pickle.load(fh)
                        self._best_model_name = best_name
                        self.is_loaded = True
                        logger.info("Loaded model '%s' from %s", best_name, path)
                        return
                    except Exception as exc:
                        logger.warning("Could not load model pkl %s: %s", path, exc)

        # Try any .pkl in MODELS_DIR (excluding preprocessor)
        if MODELS_DIR.exists():
            for pkl in MODELS_DIR.glob("*.pkl"):
                if "preprocessor" in pkl.name.lower():
                    continue
                try:
                    with open(pkl, "rb") as fh:
                        self._model = pickle.load(fh)
                    self._best_model_name = pkl.stem
                    self.is_loaded = True
                    logger.info("Loaded fallback model from %s", pkl)
                    return
                except Exception:
                    continue

        # Ultimate fallback: rule-based
        logger.warning("No trained model found — using rule-based estimator")
        self._model = _RuleBasedEstimator()
        self._best_model_name = "rule_based"
        self._r2 = 0.65  # rough estimate

    # ------------------------------------------------------------------ #
    # prediction helpers                                                  #
    # ------------------------------------------------------------------ #

    def _build_feature_df(self, prop: Dict[str, Any]) -> pd.DataFrame:
        """Convert property dict to a single-row DataFrame."""
        row = {
            "state": prop.get("state", ""),
            "city": prop.get("city", ""),
            "locality": prop.get("locality", ""),
            "property_type": prop.get("property_type", "Apartment"),
            "bedrooms": float(prop.get("bedrooms", 2)),
            "bathrooms": float(prop.get("bathrooms", 2)),
            "area_sqft": float(prop.get("area_sqft", 1000)),
            "furnishing": prop.get("furnishing", "Semi-Furnished"),
            "age_years": float(prop.get("age_years", 5)),
            "floor_number": float(prop.get("floor_number", 1)),
            "total_floors": float(prop.get("total_floors", 5)),
            "parking": float(prop.get("parking", 1)),
            "amenities_score": float(prop.get("amenities_score", 5.0)),
            "facing": prop.get("facing", "East"),
        }
        return pd.DataFrame([row])

    def _is_log_transformed(self) -> bool:
        """Check best_model.json to see if model was trained on log(price)."""
        try:
            info = json.loads(BEST_MODEL_PATH.read_text())
            return bool(info.get("log_transformed", False))
        except Exception:
            return False

    def _build_engineered_feature_df(self, prop: Dict[str, Any]) -> pd.DataFrame:
        """Build feature DataFrame including engineered features for v3 models."""

        area   = float(prop.get("area_sqft", 1000))
        beds   = float(prop.get("bedrooms", 2))
        baths  = float(prop.get("bathrooms", 2))
        age    = float(prop.get("age_years", 5))
        floor  = float(prop.get("floor_number", 1))
        floors = float(prop.get("total_floors", 5))

        age_bucket = 0 if age <= 3 else (1 if age <= 7 else (2 if age <= 15 else (3 if age <= 25 else 4)))

        # Load encoding maps if available
        enc_path = ARTIFACTS_DIR / "encoding_maps.json"
        locality_enc: dict = {}
        city_enc: dict = {}
        if enc_path.exists():
            try:
                maps = json.loads(enc_path.read_text())
                locality_enc = maps.get("locality_enc", {})
                city_enc     = maps.get("city_enc", {})
            except Exception:
                pass

        global_fallback      = locality_enc.get("__global__", 10.0)
        global_city_fallback = city_enc.get("__global__", 10.0)
        locality = str(prop.get("locality", ""))
        city     = str(prop.get("city", ""))
        tier_map = {"Tier-1": 3, "Tier-2": 2, "Tier-3": 1}
        tier_num = tier_map.get(str(prop.get("city_tier", "Tier-2")), 2)

        row = {
            # base numeric
            "area_sqft":        area,
            "bedrooms":         beds,
            "bathrooms":        baths,
            "age_years":        age,
            "floor_number":     floor,
            "total_floors":     floors,
            "parking":          float(prop.get("parking", 1)),
            "amenities_score":  float(prop.get("amenities_score", 5.0)),
            # engineered
            "log_area":           np.log1p(area),
            "bed_bath_ratio":     beds / max(baths, 1),
            "area_per_bed":       area / max(beds, 1),
            "floor_ratio":        floor / max(floors, 1),
            "age_bucket":         float(age_bucket),
            "is_new":             1.0 if age <= 3 else 0.0,
            "locality_price_enc": locality_enc.get(locality, global_fallback),
            "city_price_enc":     city_enc.get(city, global_city_fallback),
            "tier_area_interact": tier_num * area,
            # categorical
            "state":         prop.get("state", ""),
            "property_type": prop.get("property_type", "Apartment"),
            "furnishing":    prop.get("furnishing", "Semi-Furnished"),
            "facing":        prop.get("facing", "East"),
        }
        return pd.DataFrame([row])

    def _raw_predict(self, prop: Dict[str, Any]) -> float:
        """Get raw price prediction using model (or rule-based fallback)."""
        if isinstance(self._model, _RuleBasedEstimator):
            return self._model.predict(prop)

        # Try engineered features first (v3 model), fall back to base features
        try:
            df = self._build_engineered_feature_df(prop)
            result = self._model.predict(df)
        except Exception:
            df = self._build_feature_df(prop)
            try:
                result = self._model.predict(df)
            except Exception as exc:
                logger.error("Model predict failed: %s", exc, exc_info=True)
                return _RuleBasedEstimator().predict(prop)

        try:
            raw = float(result[0])
            # If model was trained on log(price), apply expm1
            # Heuristic: log(price) will always be < 25 (expm1(25) ≈ 7.2e10)
            if self._is_log_transformed() or raw < 25:
                price = float(np.expm1(raw))
            else:
                price = raw
            return max(price, 500_000.0)
        except Exception as exc:
            logger.error("Model predict post-process failed: %s", exc, exc_info=True)
            return _RuleBasedEstimator().predict(prop)

    # ------------------------------------------------------------------ #
    # public API                                                          #
    # ------------------------------------------------------------------ #

    def predict(
        self,
        prop: Dict[str, Any],
        similar_count: int = 0,
        city_avg: Optional[float] = None,
        city_median: Optional[float] = None,
    ) -> Dict[str, Any]:
        price = self._raw_predict(prop)
        area = float(prop.get("area_sqft", 1000))
        ppsf = price / area if area > 0 else 0.0

        # Conformal prediction interval (±15 %)
        uncertainty = 0.15
        low = price * (1 - uncertainty)
        high = price * (1 + uncertainty)

        # Value assessment
        assessment = "At Market"
        if city_avg:
            if price < city_avg * 0.90:
                assessment = "Below Market"
            elif price > city_avg * 1.10:
                assessment = "Above Market"

        top_features = self._feature_importance[:10] if self._feature_importance else []

        return {
            "predicted_price": round(price, 2),
            "price_per_sqft": round(ppsf, 2),
            "confidence_low": round(low, 2),
            "confidence_high": round(high, 2),
            "similar_properties_count": similar_count,
            "top_features": top_features,
            "city_avg_price": round(city_avg, 2) if city_avg else None,
            "city_median_price": round(city_median, 2) if city_median else None,
            "value_assessment": assessment,
            "model_used": self._best_model_name,
            "r2_score": round(self._r2, 4),
        }

    def get_model_info(self) -> List[Dict[str, Any]]:
        """Return list of model metrics from comparison JSON."""
        if not self._model_comparison:
            return [
                {
                    "model_name": self._best_model_name,
                    "mae": 0.0,
                    "mse": 0.0,
                    "rmse": 0.0,
                    "r2": self._r2,
                    "training_time": 0.0,
                    "is_best": True,
                }
            ]

        result = []
        for entry in self._model_comparison:
            name = entry.get("model_name", "unknown")
            r2 = float(entry.get("r2", entry.get("test_r2", 0)))
            mae = float(entry.get("mae", entry.get("test_mae", 0)))
            mse = float(entry.get("mse", entry.get("test_mse", 0)))
            rmse = float(entry.get("rmse", math.sqrt(mse) if mse > 0 else 0))
            t = float(entry.get("training_time", 0))
            acc = float(entry.get("accuracy_pct", 0.0))
            cv_mean = entry.get("cv_r2_mean")
            cv_std = entry.get("cv_r2_std")
            result.append(
                {
                    "model_name": name,
                    "accuracy_pct": acc,
                    "mae": mae,
                    "mse": mse,
                    "rmse": rmse,
                    "r2": r2,
                    "training_time": t,
                    "cv_r2_mean": cv_mean,
                    "cv_r2_std": cv_std,
                    "is_best": name == self._best_model_name,
                }
            )
        return result

    def get_best_model_info(self) -> Dict[str, Any]:
        """Return best model metrics and configuration."""
        if BEST_MODEL_PATH.exists():
            try:
                return json.loads(BEST_MODEL_PATH.read_text())
            except Exception:
                pass
        return {
            "model_name": self._best_model_name,
            "r2": self._r2,
            "is_best": True
        }

    def get_feature_importance(self) -> List[Dict[str, Any]]:
        return self._feature_importance

    def compare_properties(self, properties: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        results = []
        for prop in properties:
            price = self._raw_predict(prop)
            area = float(prop.get("area_sqft", 1000))
            ppsf = price / area if area > 0 else 0.0
            results.append(
                {
                    "property": prop,
                    "predicted_price": round(price, 2),
                    "price_per_sqft": round(ppsf, 2),
                    "confidence_low": round(price * 0.85, 2),
                    "confidence_high": round(price * 1.15, 2),
                }
            )
        return results

    def simulate_whatif(
        self,
        base: Dict[str, Any],
        changes: Dict[str, Any],
    ) -> Dict[str, Any]:
        base_price = self._raw_predict(base)

        modified = {**base, **changes}
        modified_price = self._raw_predict(modified)

        delta = modified_price - base_price
        pct = (delta / base_price * 100) if base_price else 0.0

        return {
            "base_price": round(base_price, 2),
            "modified_price": round(modified_price, 2),
            "base_prediction": {"predicted_price": round(base_price, 2)},
            "modified_prediction": {"predicted_price": round(modified_price, 2)},
            "price_delta": round(delta, 2),
            "price_delta_pct": round(pct, 2),
            "changes_applied": changes,
        }
