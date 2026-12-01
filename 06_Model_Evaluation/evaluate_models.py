"""
HousePriceAI - Model Evaluation Script
Loads all saved models and generates evaluation report + plots.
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
from sklearn.model_selection import train_test_split, learning_curve
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings("ignore")

BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR  = os.path.join(BASE_DIR, "05_Model_Development", "models")
ARTIFACTS   = os.path.join(BASE_DIR, "05_Model_Development", "models")
REPORTS_DIR = os.path.join(BASE_DIR, "06_Model_Evaluation", "reports")
FIGURES_DIR = os.path.join(REPORTS_DIR, "figures")
RAW_CSV     = os.path.join(BASE_DIR, "01_Dataset", "Raw_Dataset.csv")
PROCESSED   = os.path.join(BASE_DIR, "01_Dataset", "Processed_Dataset.csv")

os.makedirs(FIGURES_DIR, exist_ok=True)

TARGET             = "price"
NUMERIC_FEATURES   = ["area_sqft", "bedrooms", "bathrooms", "age_years",
                       "floor_number", "total_floors", "parking", "amenities_score"]
OPTIONAL_NUMERIC   = []
CATEGORICAL_FEATS  = ["state", "city", "property_type", "furnishing", "facing"]
DROP_COLS          = ["id", "locality", "listing_date"]

MODEL_DISPLAY = {
    "linear_regression":      "Linear Regression",
    "decision_tree":          "Decision Tree",
    "random_forest":          "Random Forest",
    "gradient_boosting":      "Gradient Boosting",
    "hist_gradient_boosting": "Hist Gradient Boosting",
}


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
    return X, y, df


def get_test_split(X, y, df):
    state_col = df["state"] if "state" in df.columns else None
    try:
        _, X_test, _, y_test = train_test_split(
            X, y, test_size=0.15, random_state=42,
            stratify=state_col.loc[X.index] if state_col is not None else None,
        )
    except Exception:
        _, X_test, _, y_test = train_test_split(X, y, test_size=0.15, random_state=42)
    return X_test, y_test


def load_models():
    models = {}
    for name in MODEL_DISPLAY:
        fpath = os.path.join(MODELS_DIR, f"{name}.pkl")
        if os.path.exists(fpath):
            with open(fpath, "rb") as f:
                models[name] = pickle.load(f)
    return models


def evaluate_model(pipe, X_test, y_test):
    y_pred = pipe.predict(X_test)
    mape = float(np.mean(np.abs((y_test - y_pred) / y_test)) * 100)
    accuracy_pct = round(max(0.0, min(100.0, 100.0 - mape)), 2)
    return {
        "mae":          float(mean_absolute_error(y_test, y_pred)),
        "mse":          float(mean_squared_error(y_test, y_pred)),
        "rmse":         float(np.sqrt(mean_squared_error(y_test, y_pred))),
        "r2":           float(r2_score(y_test, y_pred)),
        "mape":         mape,
        "accuracy_pct": accuracy_pct,
        "y_pred":       y_pred,
    }


def plot_actual_vs_predicted(name, display, y_test, y_pred):
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.scatter(y_test, y_pred, alpha=0.3, s=10, color="steelblue")
    mn = min(y_test.min(), y_pred.min())
    mx = max(y_test.max(), y_pred.max())
    ax.plot([mn, mx], [mn, mx], "r--", lw=1.5, label="Perfect prediction")
    ax.set_xlabel("Actual Price (₹)")
    ax.set_ylabel("Predicted Price (₹)")
    ax.set_title(f"Actual vs Predicted – {display}")
    ax.legend()
    plt.tight_layout()
    path = os.path.join(FIGURES_DIR, f"{name}_actual_vs_predicted.png")
    plt.savefig(path, dpi=100)
    plt.close()
    return path


def plot_residuals(name, display, y_test, y_pred):
    residuals = np.array(y_test) - y_pred
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ax1.scatter(y_pred, residuals, alpha=0.3, s=10, color="coral")
    ax1.axhline(0, color="k", lw=1.5, linestyle="--")
    ax1.set_xlabel("Predicted Price (₹)")
    ax1.set_ylabel("Residual (₹)")
    ax1.set_title(f"Residual Plot – {display}")

    ax2.hist(residuals, bins=50, color="steelblue", edgecolor="white")
    ax2.set_xlabel("Residual (₹)")
    ax2.set_ylabel("Frequency")
    ax2.set_title(f"Residual Distribution – {display}")

    plt.tight_layout()
    path = os.path.join(FIGURES_DIR, f"{name}_residuals.png")
    plt.savefig(path, dpi=100)
    plt.close()
    return path


def plot_learning_curve(name, display, pipe, X, y):
    try:
        # Sample for fast, responsive calculation on laptop CPU
        if len(X) > 2000:
            sample_idx = np.random.RandomState(42).choice(len(X), size=2000, replace=False)
            X_sub = X.iloc[sample_idx]
            y_sub = y.iloc[sample_idx]
        else:
            X_sub, y_sub = X, y

        # pyrefly: ignore[bad-unpacking]
        train_sizes, train_scores, val_scores = learning_curve(
            pipe, X_sub, y_sub, cv=3, scoring="r2",
            train_sizes=np.linspace(0.2, 1.0, 4),
            n_jobs=-1,
        )
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(train_sizes, train_scores.mean(axis=1), "o-", label="Train R²", color="steelblue")
        ax.plot(train_sizes, val_scores.mean(axis=1),   "o-", label="Val R²",   color="coral")
        ax.fill_between(train_sizes,
                         train_scores.mean(1) - train_scores.std(1),
                         train_scores.mean(1) + train_scores.std(1), alpha=0.1, color="steelblue")
        ax.fill_between(train_sizes,
                         val_scores.mean(1) - val_scores.std(1),
                         val_scores.mean(1) + val_scores.std(1), alpha=0.1, color="coral")
        ax.set_xlabel("Training Set Size")
        ax.set_ylabel("R² Score")
        ax.set_title(f"Learning Curve – {display}")
        ax.legend()
        plt.tight_layout()
        path = os.path.join(FIGURES_DIR, f"{name}_learning_curve.png")
        plt.savefig(path, dpi=100)
        plt.close()
        return path
    except Exception as e:
        print(f"  [WARN] Learning curve failed for {display}: {e}")
        return None


def main():
    print("\n" + "=" * 60)
    print("  HousePriceAI - Model Evaluation")
    print("=" * 60)

    X, y, df = load_data()
    X_test, y_test = get_test_split(X, y, df)
    models = load_models()

    if not models:
        print("[ERROR] No model pkl files found in", MODELS_DIR)
        sys.exit(1)

    evaluation_report = []

    for name, pipe in models.items():
        display = MODEL_DISPLAY.get(name, name)
        print(f"\n[EVAL] {display}")

        metrics = evaluate_model(pipe, X_test, y_test)
        y_pred  = metrics.pop("y_pred")

        avp_path  = plot_actual_vs_predicted(name, display, y_test, y_pred)
        res_path  = plot_residuals(name, display, y_test, y_pred)
        lc_path   = plot_learning_curve(name, display, pipe, X, y)

        print(f"  R²={metrics['r2']:.4f}  Acc={metrics['accuracy_pct']:.1f}%  MAE={metrics['mae']:,.0f}  RMSE={metrics['rmse']:,.0f}")

        evaluation_report.append({
            "model_name":   display,
            "metrics":      metrics,
            "plots": {
                "actual_vs_predicted": avp_path,
                "residuals":           res_path,
                "learning_curve":      lc_path,
            },
        })

    report_path = os.path.join(REPORTS_DIR, "model_evaluation.json")
    with open(report_path, "w") as f:
        json.dump(evaluation_report, f, indent=2, default=str)

    print(f"\n[SAVED] Evaluation report → {report_path}")
    print(f"[SAVED] Figures           → {FIGURES_DIR}")
    print("\n[DONE] Evaluation complete.")


if __name__ == "__main__":
    main()
