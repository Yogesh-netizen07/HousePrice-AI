"""Application configuration and paths."""
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent.parent.parent
DATA_DIR = BASE_DIR / "01_Dataset"
MODEL_DEV_DIR = BASE_DIR / "05_Model_Development"
ARTIFACTS_DIR = MODEL_DEV_DIR / "models"
MODELS_DIR = MODEL_DEV_DIR / "models"
EVAL_DIR = BASE_DIR / "06_Model_Evaluation"
REPORTS_DIR = EVAL_DIR / "reports"
FRONTEND_DIR = BASE_DIR / "08_Frontend" / "public"

# Data paths
RAW_DATA_PATH = DATA_DIR / "Raw_Dataset.csv"
PROCESSED_DATA_PATH = DATA_DIR / "Processed_Dataset.csv"
METADATA_DIR = DATA_DIR / "metadata"
COVERAGE_REPORT_PATH = METADATA_DIR / "national_coverage_report.json"
DATASET_INFO_PATH = METADATA_DIR / "dataset_info.json"

# Model artifact paths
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
