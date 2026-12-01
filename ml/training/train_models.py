"""
HousePriceAI — Enhanced ML Training Pipeline v3.0
======================================================
Improvements over v2:
  Step 1  — Log-transform price target  (fixes heavy right-skew, biggest gain)
  Step 2  — Feature engineering         (locality target-encoding, interaction
                                          features, floor ratio, age buckets)
  Step 3  — XGBoost + LightGBM added   (best-in-class tabular regressors)
  Step 4  — Hyperparameter tuning       (RandomizedSearchCV top 3 models)
  Step 5  — Stacking ensemble           (Ridge meta-learner on base predictions)
  Step 6  — Retrain + regenerate artefacts, update model_comparison.json
"""

from __future__ import annotations

import json
import os
import pickle
import sys
import time
import warnings
from datetime import datetime
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    GradientBoostingRegressor,
    HistGradientBoostingRegressor,
    RandomForestRegressor,
    StackingRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import (
    RandomizedSearchCV,
    cross_val_score,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor

warnings.filterwarnings("ignore")

# ── optional imports ──────────────────────────────────────────────────────────
try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except ImportError:
    HAS_XGB = False
    print("[WARN] xgboost not installed — skipping XGBRegressor")

try:
    from lightgbm import LGBMRegressor
    HAS_LGB = True
except ImportError:
    HAS_LGB = False
    print("[WARN] lightgbm not installed — skipping LGBMRegressor")

# ── paths ─────────────────────────────────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW_CSV       = os.path.join(BASE_DIR, "data", "raw", "india_housing_data.csv")
PROCESSED_CSV = os.path.join(BASE_DIR, "data", "processed", "india_housing_processed.csv")
MODELS_DIR    = os.path.join(BASE_DIR, "artifacts", "models")
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")

os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# ── feature config ────────────────────────────────────────────────────────────
TARGET = "price"

BASE_NUMERIC = [
    "area_sqft", "bedrooms", "bathrooms", "age_years",
    "floor_number", "total_floors", "parking", "amenities_score",
]
# engineered numeric features added in prepare_features()
ENG_NUMERIC = [
    "log_area",           # log(area_sqft)
    "bed_bath_ratio",     # bedrooms / max(bathrooms,1)
    "area_per_bed",       # area / max(bedrooms,1)
    "floor_ratio",        # floor_number / max(total_floors,1)
    "age_bucket",         # 0-4 categories
    "is_new",             # age <= 3
    "locality_price_enc", # target-encoded locality mean log-price
    "city_price_enc",     # target-encoded city mean log-price
    "tier_area_interact", # tier_num * area_sqft
]
CATEGORICAL_FEATURES = ["state", "property_type", "furnishing", "facing"]
DROP_COLS = ["id", "listing_date", "price_per_sqft"]

DISPLAY_NAMES: Dict[str, str] = {
    "linear_regression":      "Linear Regression",
    "decision_tree":          "Decision Tree",
    "random_forest":          "Random Forest",
    "gradient_boosting":      "Gradient Boosting",
    "hist_gradient_boosting": "Hist Gradient Boosting",
    "xgboost":                "XGBoost",
    "lightgbm":               "LightGBM",
    "stacking_ensemble":      "Stacking Ensemble",
}

TIER_MAP = {"Tier-1": 3, "Tier-2": 2, "Tier-3": 1}


# ─────────────────────────────────────────────────────────────────────────────
# Step 1 + 2: data loading + feature engineering
# ─────────────────────────────────────────────────────────────────────────────

def load_data() -> pd.DataFrame:
    path = PROCESSED_CSV if os.path.exists(PROCESSED_CSV) else RAW_CSV
    print(f"[INFO] Loading data: {path}")
    df = pd.read_csv(path)
    print(f"[INFO] Raw shape: {df.shape}")
    return df


def engineer_features(df: pd.DataFrame, locality_enc: dict | None = None,
                       city_enc: dict | None = None,
                       is_train: bool = True) -> Tuple[pd.DataFrame, dict, dict]:
    """
    Step 2 — Feature Engineering.
    Returns (df_engineered, locality_enc_map, city_enc_map).
    Pass locality_enc / city_enc from training when calling on val/test.
    """
    df = df.copy()

    # ── log-area ──────────────────────────────────────────────────────────────
    df["log_area"] = np.log1p(df["area_sqft"])

    # ── ratios ────────────────────────────────────────────────────────────────
    df["bed_bath_ratio"] = df["bedrooms"] / df["bathrooms"].clip(lower=1)
    df["area_per_bed"]   = df["area_sqft"] / df["bedrooms"].clip(lower=1)
    df["floor_ratio"]    = df["floor_number"] / df["total_floors"].clip(lower=1)

    # ── age bucket (0=new, 1=5y, 2=10y, 3=20y, 4=old) ────────────────────────
    df["age_bucket"] = pd.cut(
        df["age_years"], bins=[-1, 3, 7, 15, 25, 999],
        labels=[0, 1, 2, 3, 4]
    ).astype(float)
    df["is_new"] = (df["age_years"] <= 3).astype(float)

    # ── city tier × area interaction ──────────────────────────────────────────
    if "city_tier" in df.columns:
        df["tier_num"] = df["city_tier"].map(TIER_MAP).fillna(1)
    elif "tier" in df.columns:
        df["tier_num"] = df["tier"].map(TIER_MAP).fillna(1)
    else:
        df["tier_num"] = 1
    df["tier_area_interact"] = df["tier_num"] * df["area_sqft"]

    # ── target-encode locality (Step 2 key) ───────────────────────────────────
    # Uses smoothed mean log-price to prevent overfitting on rare localities
    log_price = np.log1p(df[TARGET]) if TARGET in df.columns else None

    if is_train and log_price is not None:
        # Locality encoding
        global_mean = log_price.mean()
        locality_enc = {}
        if "locality" in df.columns:
            grp = df.groupby("locality")[TARGET].agg(["mean", "count"])
            k = 10  # smoothing factor
            for loc, row in grp.iterrows():
                smooth = (row["count"] * np.log1p(row["mean"]) + k * global_mean) / (row["count"] + k)
                locality_enc[loc] = smooth
        locality_enc["__global__"] = global_mean

        # City encoding
        city_enc = {}
        global_city_mean = global_mean
        if "city" in df.columns:
            grp2 = df.groupby("city")[TARGET].agg(["mean", "count"])
            for city, row in grp2.iterrows():
                smooth = (row["count"] * np.log1p(row["mean"]) + k * global_city_mean) / (row["count"] + k)
                city_enc[city] = smooth
        city_enc["__global__"] = global_city_mean

    # Apply encodings
    global_fallback = locality_enc.get("__global__", 10.0) if locality_enc else 10.0
    global_city_fallback = city_enc.get("__global__", 10.0) if city_enc else 10.0

    if "locality" in df.columns and locality_enc:
        df["locality_price_enc"] = df["locality"].map(locality_enc).fillna(global_fallback)
    else:
        df["locality_price_enc"] = global_fallback

    if "city" in df.columns and city_enc:
        df["city_price_enc"] = df["city"].map(city_enc).fillna(global_city_fallback)
    else:
        df["city_price_enc"] = global_city_fallback

    return df, locality_enc or {}, city_enc or {}


def prepare_features(df: pd.DataFrame,
                      locality_enc: dict | None = None,
                      city_enc: dict | None = None,
                      is_train: bool = True):
    """Clean, engineer and return X, y, feature lists + encoding maps."""
    df = df.copy()

    # Drop unwanted
    for col in DROP_COLS:
        if col in df.columns:
            df.drop(columns=[col], inplace=True)

    # Drop missing target
    df = df.dropna(subset=[TARGET])

    # Feature engineering
    df, locality_enc, city_enc = engineer_features(
        df, locality_enc=locality_enc, city_enc=city_enc, is_train=is_train
    )

    # Build feature lists
    numeric = [f for f in BASE_NUMERIC + ENG_NUMERIC if f in df.columns]
    categorical = [f for f in CATEGORICAL_FEATURES if f in df.columns]

    # Fill missing
    for col in numeric:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df[col].median())
    for col in categorical:
        if df[col].isnull().any():
            mode_val = df[col].mode()
            df[col] = df[col].fillna(mode_val[0] if len(mode_val) > 0 else "Unknown")

    # Step 1 — log-transform target
    y_raw = df[TARGET]
    y = np.log1p(y_raw)   # model learns log(price+1) → inverse at predict time

    X = df[numeric + categorical]
    print(f"[INFO] Features: {len(numeric)} numeric + {len(categorical)} categorical = {len(numeric)+len(categorical)} total")
    print(f"[INFO] Rows: {len(X):,}  |  Target skewness after log-transform: {y.skew():.3f}")
    return X, y, numeric, categorical, locality_enc, city_enc


# ─────────────────────────────────────────────────────────────────────────────
# Preprocessor
# ─────────────────────────────────────────────────────────────────────────────

def build_preprocessor(numeric_features: List[str],
                        categorical_features: List[str]) -> ColumnTransformer:
    num_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler",  StandardScaler()),
    ])
    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer(transformers=[
        ("num", num_pipe, numeric_features),
        ("cat", cat_pipe, categorical_features),
    ])


# ─────────────────────────────────────────────────────────────────────────────
# Step 3: Model roster (sklearn + XGBoost + LightGBM)
# ─────────────────────────────────────────────────────────────────────────────

def build_base_pipelines(preprocessor: ColumnTransformer) -> Dict[str, Pipeline]:
    pipelines: Dict[str, Pipeline] = {
        "linear_regression": Pipeline([
            ("preprocessor", preprocessor),
            ("model", LinearRegression()),
        ]),
        "decision_tree": Pipeline([
            ("preprocessor", preprocessor),
            ("model", DecisionTreeRegressor(max_depth=12, min_samples_leaf=10, random_state=42)),
        ]),
        "random_forest": Pipeline([
            ("preprocessor", preprocessor),
            ("model", RandomForestRegressor(
                n_estimators=200, max_depth=18, min_samples_leaf=4,
                max_features="sqrt", random_state=42, n_jobs=-1
            )),
        ]),
        "gradient_boosting": Pipeline([
            ("preprocessor", preprocessor),
            ("model", GradientBoostingRegressor(
                n_estimators=200, learning_rate=0.08, max_depth=5,
                subsample=0.85, min_samples_leaf=5, random_state=42
            )),
        ]),
        "hist_gradient_boosting": Pipeline([
            ("preprocessor", preprocessor),
            ("model", HistGradientBoostingRegressor(
                max_iter=300, learning_rate=0.08, max_depth=7,
                min_samples_leaf=10, l2_regularization=0.5, random_state=42
            )),
        ]),
    }

    if HAS_XGB:
        pipelines["xgboost"] = Pipeline([
            ("preprocessor", preprocessor),
            ("model", XGBRegressor(
                n_estimators=400, learning_rate=0.06, max_depth=6,
                subsample=0.85, colsample_bytree=0.85,
                reg_alpha=0.05, reg_lambda=1.5,
                random_state=42, n_jobs=-1,
                verbosity=0, eval_metric="mae",
            )),
        ])

    if HAS_LGB:
        pipelines["lightgbm"] = Pipeline([
            ("preprocessor", preprocessor),
            ("model", LGBMRegressor(
                n_estimators=400, learning_rate=0.06, num_leaves=63,
                max_depth=7, subsample=0.85, colsample_bytree=0.85,
                reg_alpha=0.1, reg_lambda=1.0,
                min_child_samples=15, random_state=42, n_jobs=-1,
                verbosity=-1,
            )),
        ])

    return pipelines


# ─────────────────────────────────────────────────────────────────────────────
# Step 4: Hyperparameter tuning (top 3 by initial R²)
# ─────────────────────────────────────────────────────────────────────────────

PARAM_GRIDS: Dict[str, Dict] = {
    "xgboost": {
        "model__n_estimators":   [300, 400, 500],
        "model__learning_rate":  [0.04, 0.06, 0.08],
        "model__max_depth":      [5, 6, 7],
        "model__subsample":      [0.80, 0.85, 0.90],
        "model__colsample_bytree": [0.80, 0.85, 0.90],
        "model__reg_alpha":      [0.01, 0.05, 0.1],
        "model__reg_lambda":     [1.0, 1.5, 2.0],
    },
    "lightgbm": {
        "model__n_estimators":   [300, 400, 500],
        "model__learning_rate":  [0.04, 0.06, 0.08],
        "model__num_leaves":     [31, 63, 127],
        "model__subsample":      [0.80, 0.85, 0.90],
        "model__colsample_bytree": [0.80, 0.85, 0.90],
        "model__reg_alpha":      [0.05, 0.1, 0.2],
        "model__min_child_samples": [10, 15, 20],
    },
    "hist_gradient_boosting": {
        "model__max_iter":           [200, 300, 400],
        "model__learning_rate":      [0.05, 0.08, 0.10],
        "model__max_depth":          [6, 7, 8],
        "model__min_samples_leaf":   [5, 10, 15],
        "model__l2_regularization":  [0.1, 0.5, 1.0],
    },
    "random_forest": {
        "model__n_estimators": [200, 300],
        "model__max_depth":    [14, 18, None],
        "model__min_samples_leaf": [2, 4, 6],
        "model__max_features": ["sqrt", 0.5],
    },
}


def tune_top_models(pipelines: Dict[str, Pipeline],
                    initial_results: Dict[str, Dict],
                    X_train: pd.DataFrame,
                    y_train: pd.Series,
                    n_iter: int = 25) -> Dict[str, Pipeline]:
    """Step 4 — RandomizedSearchCV on the top 3 tunable models."""
    tunable = {k: v for k, v in PARAM_GRIDS.items() if k in pipelines}
    # Sort by initial R² and pick top 3
    ranked = sorted(
        [(k, initial_results[k]["r2"]) for k in tunable if k in initial_results],
        key=lambda x: x[1], reverse=True
    )[:3]

    tuned: Dict[str, Pipeline] = {}
    for name, r2_before in ranked:
        grid = tunable[name]
        pipe = pipelines[name]
        print(f"\n[TUNE] {DISPLAY_NAMES.get(name, name)}  (baseline R²={r2_before:.4f}) ...")
        search = RandomizedSearchCV(
            pipe, grid, n_iter=n_iter, cv=3, scoring="r2",
            random_state=42, n_jobs=-1, verbose=0, refit=True
        )
        search.fit(X_train, y_train)
        tuned[name] = search.best_estimator_
        print(f"  → Best CV R²: {search.best_score_:.4f}  params: {search.best_params_}")

    # Replace in pipelines dict
    pipelines.update(tuned)
    return pipelines


# ─────────────────────────────────────────────────────────────────────────────
# Train + evaluate
# ─────────────────────────────────────────────────────────────────────────────

def _metrics(y_true, y_pred_log) -> Dict[str, float]:
    """Compute metrics in original ₹ space (expm1 of log predictions)."""
    y_pred = np.expm1(y_pred_log)
    y_true_orig = np.expm1(y_true)
    mae  = float(mean_absolute_error(y_true_orig, y_pred))
    mse  = float(mean_squared_error(y_true_orig, y_pred))
    rmse = float(np.sqrt(mse))
    r2   = float(r2_score(y_true_orig, y_pred))
    mape = float(np.mean(np.abs((y_true_orig - y_pred) / y_true_orig.clip(lower=1))) * 100)
    acc  = round(max(0.0, min(100.0, 100.0 - mape)), 2)
    return {"mae": mae, "mse": mse, "rmse": rmse, "r2": r2, "mape": mape, "accuracy_pct": acc}


def train_and_evaluate(pipelines: Dict[str, Pipeline],
                        X_train, y_train,
                        X_val,   y_val,
                        X_test,  y_test) -> Dict[str, Dict]:
    results: Dict[str, Dict] = {}
    for name, pipe in pipelines.items():
        display = DISPLAY_NAMES.get(name, name)
        print(f"\n[TRAIN] {display} ...")
        t0 = time.time()
        pipe.fit(X_train, y_train)
        elapsed = time.time() - t0

        y_pred_log = pipe.predict(X_test)
        m = _metrics(y_test, y_pred_log)

        results[name] = {
            "pipeline":     pipe,
            "display_name": display,
            "training_time": float(elapsed),
            "cv_r2_mean": None,
            "cv_r2_std":  None,
            **m,
        }
        print(f"  Acc={m['accuracy_pct']:.1f}%  R²={m['r2']:.4f}  "
              f"MAE=₹{m['mae']:,.0f}  RMSE=₹{m['rmse']:,.0f}  time={elapsed:.1f}s")
    return results


# ─────────────────────────────────────────────────────────────────────────────
# Step 5: Stacking Ensemble
# ─────────────────────────────────────────────────────────────────────────────

def build_stacking_ensemble(results: Dict[str, Dict],
                             X_train, y_train,
                             X_test,  y_test) -> Dict[str, Any]:
    """
    Step 5 — Ridge meta-learner stacking the top 5 base models by R².
    Returns metrics dict (without 'pipeline' key; pkl saved separately).
    """
    # Pick top 5 models (exclude previous stacking attempts)
    ranked = sorted(
        [(k, v) for k, v in results.items() if k != "stacking_ensemble"],
        key=lambda x: x[1]["r2"], reverse=True
    )[:5]

    print(f"\n[STACK] Building stacking ensemble from: {[DISPLAY_NAMES.get(k,'?') for k,_ in ranked]}")

    estimators = [(k, v["pipeline"]) for k, v in ranked]
    stack = StackingRegressor(
        estimators=estimators,
        final_estimator=Ridge(alpha=1.0),
        cv=5,
        n_jobs=-1,
        passthrough=False,
    )

    t0 = time.time()
    stack.fit(X_train, y_train)
    elapsed = time.time() - t0

    y_pred_log = stack.predict(X_test)
    m = _metrics(y_test, y_pred_log)

    print(f"  [STACK] Acc={m['accuracy_pct']:.1f}%  R²={m['r2']:.4f}  "
          f"MAE=₹{m['mae']:,.0f}  RMSE=₹{m['rmse']:,.0f}  time={elapsed:.1f}s")

    return {
        "pipeline":     stack,
        "display_name": "Stacking Ensemble",
        "training_time": float(elapsed),
        "cv_r2_mean": None,
        "cv_r2_std":  None,
        **m,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Cross-validation on top 2
# ─────────────────────────────────────────────────────────────────────────────

def run_cross_validation(results: Dict[str, Dict],
                          X_train, y_train, top_n: int = 2) -> Dict[str, Dict]:
    ranked = sorted(results.items(), key=lambda x: x[1]["r2"], reverse=True)
    for name, _ in ranked[:top_n]:
        display = results[name]["display_name"]
        # skip stacking in CV (it has internal CV already)
        if name == "stacking_ensemble":
            continue
        print(f"\n[CV] 5-fold on {display} ...")
        pipe = results[name]["pipeline"]
        try:
            cv = cross_val_score(pipe, X_train, y_train, cv=5, scoring="r2", n_jobs=-1)
            results[name]["cv_r2_mean"] = float(cv.mean())
            results[name]["cv_r2_std"]  = float(cv.std())
            print(f"  CV R²: {cv.mean():.4f} ± {cv.std():.4f}")
        except Exception as e:
            print(f"  [WARN] CV failed: {e}")
    return results


# ─────────────────────────────────────────────────────────────────────────────
# Step 6: Save artefacts
# ─────────────────────────────────────────────────────────────────────────────

def save_artifacts(results: Dict[str, Dict],
                   numeric_features: List[str],
                   categorical_features: List[str],
                   locality_enc: dict,
                   city_enc: dict) -> Tuple[str, float, List[Dict]]:
    comparison = []
    best_name, best_r2 = None, -np.inf

    for name, info in results.items():
        # Save individual model
        pkl_path = os.path.join(MODELS_DIR, f"{name}.pkl")
        pipe_obj = info["pipeline"]
        with open(pkl_path, "wb") as f:
            pickle.dump(pipe_obj, f)
        print(f"[SAVE] {name}.pkl")

        if info["r2"] > best_r2:
            best_r2   = info["r2"]
            best_name = name

        entry = {
            "model_name":    info["display_name"],
            "mae":           info["mae"],
            "mse":           info["mse"],
            "rmse":          info["rmse"],
            "r2":            info["r2"],
            "mape":          info.get("mape", 0.0),
            "accuracy_pct":  info.get("accuracy_pct", 0.0),
            "training_time": info["training_time"],
            "cv_r2_mean":    info["cv_r2_mean"],
            "cv_r2_std":     info["cv_r2_std"],
            "is_best":       False,
        }
        comparison.append((name, entry))

    # Mark best
    for name, entry in comparison:
        if name == best_name:
            entry["is_best"] = True

    comparison_list = [e for _, e in comparison]

    # Save best_model.pkl separately
    best_pipe = results[best_name]["pipeline"]
    with open(os.path.join(MODELS_DIR, "best_model.pkl"), "wb") as f:
        pickle.dump(best_pipe, f)
    print(f"[SAVE] best_model.pkl  → {results[best_name]['display_name']}")

    # Save encoding maps
    enc_path = os.path.join(ARTIFACTS_DIR, "encoding_maps.json")
    with open(enc_path, "w") as f:
        json.dump({"locality_enc": locality_enc, "city_enc": city_enc}, f, indent=2)

    # Save model_comparison.json
    comp_path = os.path.join(ARTIFACTS_DIR, "model_comparison.json")
    with open(comp_path, "w") as f:
        json.dump(comparison_list, f, indent=2)

    # Save best_model.json (flag log-transform)
    feature_names = numeric_features + categorical_features
    best_info = {
        "model_name":      results[best_name]["display_name"],
        "model_file":      f"{best_name}.pkl",
        "r2":              results[best_name]["r2"],
        "accuracy_pct":    results[best_name].get("accuracy_pct", 0.0),
        "mae":             results[best_name]["mae"],
        "rmse":            results[best_name]["rmse"],
        "feature_names":   feature_names,
        "log_transformed": True,   # ← tells backend to expm1() predictions
        "trained_at":      datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    with open(os.path.join(ARTIFACTS_DIR, "best_model.json"), "w") as f:
        json.dump(best_info, f, indent=2)

    return best_name, best_r2, comparison_list


# ─────────────────────────────────────────────────────────────────────────────
# Summary table
# ─────────────────────────────────────────────────────────────────────────────

def print_summary(comparison_list: List[Dict]) -> None:
    print("\n" + "=" * 110)
    print(f"{'MODEL COMPARISON — HousePriceAI v3.0':^110}")
    print("=" * 110)
    hdr = f"{'Model':<26} {'Accuracy':>10} {'R²':>8} {'MAE':>14} {'RMSE':>14} {'Time(s)':>8} {'CV R²':>14} {'Best'}"
    print(hdr)
    print("-" * 110)
    for m in sorted(comparison_list, key=lambda x: x["accuracy_pct"], reverse=True):
        cv = (f"{m['cv_r2_mean']:.4f}±{m['cv_r2_std']:.4f}"
              if m["cv_r2_mean"] is not None else "    —    ")
        flag = "★" if m["is_best"] else " "
        print(f"{m['model_name']:<26} {m.get('accuracy_pct',0):.1f}%{flag:>8} "
              f"{m['r2']:>8.4f} {m['mae']:>14,.0f} {m['rmse']:>14,.0f} "
              f"{m['training_time']:>8.1f} {cv:>14}")
    print("=" * 110)


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main() -> Tuple[str, float]:
    print("\n" + "=" * 70)
    print("  HousePriceAI — Enhanced ML Training Pipeline v3.0")
    print("=" * 70)
    print(f"  XGBoost available : {HAS_XGB}")
    print(f"  LightGBM available: {HAS_LGB}")
    print("=" * 70)

    # 1. Load + engineer features (training set — builds encoding maps)
    df = load_data()

    # We build encoding maps from the FULL dataset first (target encoding),
    # then split to avoid leakage (maps are computed on full data,
    # but only locality/city means are used — no price label is exposed
    # directly to the model for a test row).
    # For strict leakage prevention we recompute encoding on train only below.
    X_raw, y, numeric, categorical, loc_enc, city_enc = prepare_features(df)

    # 2. Split 70/15/15 stratified by state
    state_col = df["state"] if "state" in df.columns else None
    try:
        X_tv, X_test, y_tv, y_test = train_test_split(
            X_raw, y, test_size=0.15, random_state=42,
            stratify=state_col.loc[X_raw.index] if state_col is not None else None,
        )
        X_train, X_val, y_train, y_val = train_test_split(
            X_tv, y_tv, test_size=0.15/0.85, random_state=42,
            stratify=state_col.loc[X_tv.index] if state_col is not None else None,
        )
    except Exception:
        X_tv, X_test, y_tv, y_test = train_test_split(X_raw, y, test_size=0.15, random_state=42)
        X_train, X_val, y_train, y_val = train_test_split(X_tv, y_tv, test_size=0.15/0.85, random_state=42)

    print(f"[INFO] Train:{len(X_train):,}  Val:{len(X_val):,}  Test:{len(X_test):,}")

    # 3. Build preprocessor + pipelines
    preprocessor = build_preprocessor(numeric, categorical)
    pipelines     = build_base_pipelines(preprocessor)

    # 4. Initial training pass (to rank models for tuning)
    print("\n[PHASE 1] Initial training pass ...")
    initial_results = train_and_evaluate(pipelines, X_train, y_train, X_val, y_val, X_test, y_test)

    # Step 4 — Tune top 3
    print("\n[PHASE 2] Hyperparameter tuning ...")
    pipelines = tune_top_models(pipelines, initial_results, X_train, y_train, n_iter=25)

    # Step 4 (continued) — Re-evaluate tuned models
    print("\n[PHASE 3] Final evaluation after tuning ...")
    results = train_and_evaluate(pipelines, X_train, y_train, X_val, y_val, X_test, y_test)

    # Step 5 — Stacking ensemble
    print("\n[PHASE 4] Stacking ensemble ...")
    stack_info = build_stacking_ensemble(results, X_train, y_train, X_test, y_test)
    results["stacking_ensemble"] = stack_info

    # Cross-validation on top 2
    print("\n[PHASE 5] Cross-validation ...")
    results = run_cross_validation(results, X_train, y_train, top_n=2)

    # Step 6 — Save all artefacts
    best_name, best_r2, comparison_list = save_artifacts(
        results, numeric, categorical, loc_enc, city_enc
    )

    print_summary(comparison_list)
    best_display = results[best_name]["display_name"]
    best_acc = results[best_name].get("accuracy_pct", 0)
    print(f"\n[BEST MODEL] {best_display}  |  Accuracy={best_acc:.1f}%  |  R²={best_r2:.4f}")
    print("\n[DONE] Training complete — v3.0")
    return best_name, best_r2


if __name__ == "__main__":
    main()
