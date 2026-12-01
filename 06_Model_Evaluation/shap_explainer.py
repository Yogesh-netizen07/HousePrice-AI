"""
HousePriceAI - SHAP Explainability Script
Computes feature importances using SHAP (or sklearn fallback).
"""

import os
import sys
import json
import pickle
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split

warnings.filterwarnings("ignore")

BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR  = os.path.join(BASE_DIR, "05_Model_Development", "models")
ARTIFACTS   = os.path.join(BASE_DIR, "05_Model_Development", "models")
FIGURES_DIR = os.path.join(BASE_DIR, "06_Model_Evaluation", "reports", "figures")
RAW_CSV     = os.path.join(BASE_DIR, "01_Dataset", "Raw_Dataset.csv")
PROCESSED   = os.path.join(BASE_DIR, "01_Dataset", "Processed_Dataset.csv")

os.makedirs(FIGURES_DIR, exist_ok=True)

TARGET            = "price"
NUMERIC_FEATURES  = ["area_sqft", "bedrooms", "bathrooms", "age_years",
                      "floor_number", "total_floors", "parking", "amenities_score"]
OPTIONAL_NUMERIC  = []
CATEGORICAL_FEATS = ["state", "city", "property_type", "furnishing", "facing"]
DROP_COLS         = ["id", "locality", "listing_date"]


def load_data():
    path = PROCESSED if os.path.exists(PROCESSED) else RAW_CSV
    df = pd.read_csv(path)
    for col in DROP_COLS:
        if col in df.columns:
            df.drop(columns=[col], inplace=True)
    df = df.dropna(subset=[TARGET])

    numeric = [f for f in NUMERIC_FEATURES if f in df.columns]
    for opt in OPTIONAL_NUMERIC:
        if opt in df.columns:
            numeric.append(opt)
    categorical = [f for f in CATEGORICAL_FEATS if f in df.columns]

    for col in numeric:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df[col].median())
    for col in categorical:
        if df[col].isnull().any():
            mode_val = df[col].mode()
            df[col] = df[col].fillna(mode_val[0] if len(mode_val) > 0 else "Unknown")

    X = df[numeric + categorical]
    y = df[TARGET]
    return X, y, numeric, categorical


def get_test_split(X, y):
    try:
        _, X_test, _, y_test = train_test_split(X, y, test_size=0.15, random_state=42)
    except Exception:
        X_test, y_test = X.iloc[:int(len(X) * 0.15)], y.iloc[:int(len(y) * 0.15)]
    return X_test, y_test


def load_best_model():
    path = os.path.join(MODELS_DIR, "best_model.pkl")
    with open(path, "rb") as f:
        return pickle.load(f)


def get_feature_names_from_pipeline(pipe, numeric_features, categorical_features):
    """Extract output feature names after preprocessing."""
    try:
        preprocessor = pipe.named_steps["preprocessor"]
        ohe = preprocessor.named_transformers_["cat"]
        cat_names = list(ohe.get_feature_names_out(categorical_features))
        return numeric_features + cat_names
    except Exception:
        return numeric_features + categorical_features


def try_shap(pipe, X_test, numeric_features, categorical_features):
    """Attempt SHAP explanation. Returns (shap_values, feature_names) or None."""
    try:
        import shap
        preprocessor = pipe.named_steps["preprocessor"]
        model        = pipe.named_steps["model"]

        X_transformed = preprocessor.transform(X_test)
        feature_names  = get_feature_names_from_pipeline(pipe, numeric_features, categorical_features)

        # Try TreeExplainer first
        try:
            explainer   = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(X_transformed)
            print("[SHAP] TreeExplainer succeeded.")
            return shap_values, feature_names, explainer, X_transformed
        except Exception as e:
            print(f"[SHAP] TreeExplainer failed ({e}), trying LinearExplainer ...")

        # LinearExplainer fallback
        try:
            explainer   = shap.LinearExplainer(model, X_transformed)
            shap_values = explainer.shap_values(X_transformed)
            print("[SHAP] LinearExplainer succeeded.")
            return shap_values, feature_names, explainer, X_transformed
        except Exception as e2:
            print(f"[SHAP] LinearExplainer also failed ({e2}).")
            return None

    except ImportError:
        print("[SHAP] shap package not installed; using fallback.")
        return None


def sklearn_feature_importance_fallback(pipe, numeric_features, categorical_features):
    """Use sklearn model's feature_importances_ or coef_ as fallback."""
    model         = pipe.named_steps["model"]
    feature_names = get_feature_names_from_pipeline(pipe, numeric_features, categorical_features)

    if hasattr(model, "feature_importances_"):
        importances = model.feature_importances_
        source      = "feature_importances_"
    elif hasattr(model, "coef_"):
        importances = np.abs(model.coef_)
        source      = "coef_ (abs)"
    else:
        # Equal weights fallback
        importances = np.ones(len(feature_names)) / len(feature_names)
        source      = "uniform fallback"

    # Pad/trim if length mismatch
    if len(importances) != len(feature_names):
        min_len     = min(len(importances), len(feature_names))
        importances = importances[:min_len]
        feature_names = feature_names[:min_len]

    print(f"[FALLBACK] Using {source} for feature importances.")
    return importances, feature_names


def build_importance_list(importances, feature_names, shap_values=None):
    """Build sorted feature importance list with direction."""
    total = np.abs(importances).sum()
    if total == 0:
        total = 1.0

    result = []
    for i, name in enumerate(feature_names):
        imp = float(np.abs(importances[i]) / total)
        # Determine direction from shap mean or raw importance sign
        if shap_values is not None:
            direction = "positive" if np.mean(shap_values[:, i]) >= 0 else "negative"
        else:
            direction = "positive" if importances[i] >= 0 else "negative"
        result.append({"feature": name, "importance": imp, "direction": direction})

    result.sort(key=lambda x: x["importance"], reverse=True)
    return result


def save_shap_summary_plot(shap_values, feature_names, X_transformed):
    try:
        import shap
        # Use a sample for speed
        sample_size = min(500, X_transformed.shape[0])
        idx = np.random.choice(X_transformed.shape[0], sample_size, replace=False)
        fig, ax = plt.subplots(figsize=(10, 8))
        shap.summary_plot(
            shap_values[idx], X_transformed[idx],
            feature_names=feature_names,
            show=False, max_display=20,
        )
        path = os.path.join(FIGURES_DIR, "shap_summary.png")
        plt.savefig(path, dpi=100, bbox_inches="tight")
        plt.close()
        print(f"[SAVED] SHAP summary plot → {path}")
        return path
    except Exception as e:
        print(f"[WARN] Could not save SHAP summary plot: {e}")
        return None


def save_bar_importance_plot(importance_list):
    top = importance_list[:20]
    names   = [x["feature"] for x in reversed(top)]
    values  = [x["importance"] for x in reversed(top)]
    colors  = ["steelblue" if x["direction"] == "positive" else "coral" for x in reversed(top)]

    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(names, values, color=colors)
    ax.set_xlabel("Relative Importance")
    ax.set_title("Top 20 Feature Importances")
    plt.tight_layout()
    path = os.path.join(FIGURES_DIR, "feature_importance_bar.png")
    plt.savefig(path, dpi=100)
    plt.close()
    print(f"[SAVED] Feature importance bar chart → {path}")
    return path


def main():
    print("\n" + "=" * 60)
    print("  HousePriceAI - SHAP Explainability")
    print("=" * 60)

    X, y, numeric_features, categorical_features = load_data()
    X_test, y_test = get_test_split(X, y)
    pipe = load_best_model()

    print("[INFO] Best model loaded.")

    # Try SHAP
    shap_result = try_shap(pipe, X_test, numeric_features, categorical_features)

    if shap_result is not None:
        shap_values, feature_names, explainer, X_transformed = shap_result
        mean_abs_shap  = np.abs(shap_values).mean(axis=0)
        importance_list = build_importance_list(mean_abs_shap, feature_names, shap_values)
        save_shap_summary_plot(shap_values, feature_names, X_transformed)
    else:
        importances, feature_names = sklearn_feature_importance_fallback(
            pipe, numeric_features, categorical_features
        )
        importance_list = build_importance_list(importances, feature_names)

    # Save bar chart
    save_bar_importance_plot(importance_list)

    # Save feature_importance.json
    fi_path = os.path.join(ARTIFACTS, "feature_importance.json")
    with open(fi_path, "w") as f:
        json.dump(importance_list, f, indent=2)
    print(f"[SAVED] feature_importance.json → {fi_path}")

    # Print top 10
    print("\n[TOP 10 FEATURES]")
    print(f"{'Rank':<5} {'Feature':<35} {'Importance':>12} {'Direction'}")
    print("-" * 60)
    for i, item in enumerate(importance_list[:10], 1):
        print(f"{i:<5} {item['feature']:<35} {item['importance']:>12.4f} {item['direction']}")

    print("\n[DONE] Explainability complete.")


if __name__ == "__main__":
    main()
