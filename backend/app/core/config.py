"""Application configuration and paths."""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent.parent.parent
DATA_DIR = BASE_DIR / "data"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
REPORTS_DIR = BASE_DIR / "reports"
FRONTEND_DIR = BASE_DIR / "frontend" / "public"

# Data paths
RAW_DATA_PATH = DATA_DIR / "raw" / "india_housing_data.csv"
PROCESSED_DATA_PATH = DATA_DIR / "processed" / "india_housing_processed.csv"
METADATA_DIR = DATA_DIR / "metadata"
COVERAGE_REPORT_PATH = METADATA_DIR / "national_coverage_report.json"
DATASET_INFO_PATH = METADATA_DIR / "dataset_info.json"

# Model artifact paths
MODELS_DIR = ARTIFACTS_DIR / "models"
PREPROCESSOR_PATH = MODELS_DIR / "preprocessor.pkl"
MODEL_COMPARISON_PATH = ARTIFACTS_DIR / "model_comparison.json"
BEST_MODEL_PATH = ARTIFACTS_DIR / "best_model.json"
FEATURE_IMPORTANCE_PATH = ARTIFACTS_DIR / "feature_importance.json"

# App settings
APP_VERSION = "1.0.0"
APP_NAME = "HousePriceAI"
CORS_ORIGINS = ["*"]  # In production, restrict this

# Model settings
TARGET_COLUMN = "price"
RANDOM_SEED = 42
