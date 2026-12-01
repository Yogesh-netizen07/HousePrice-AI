"""
Indian Housing Data Preprocessing Pipeline
Complete, importable module with DataLoader, DataCleaner, FeatureEngineer, ModelPreprocessor.
"""

import os
import json
import pickle
import logging
import numpy as np
import pandas as pd
from datetime import datetime
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# DataLoader
# ---------------------------------------------------------------------------

class DataLoader:
    """Loads and validates raw housing data."""

    def load_raw_data(self, filepath: str) -> pd.DataFrame:
        """Load CSV data from filepath and return a DataFrame."""
        logger.info(f"Loading data from: {filepath}")
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Data file not found: {filepath}")
        df = pd.read_csv(filepath)
        logger.info(f"Loaded {len(df):,} rows, {len(df.columns)} columns")
        return df

    def validate_data(self, df: pd.DataFrame) -> dict:
        """Validate dataframe and return a validation report."""
        logger.info("Validating data...")
        report = {
            "total_records": len(df),
            "total_columns": len(df.columns),
            "columns": list(df.columns),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "missing_counts": df.isnull().sum().to_dict(),
            "missing_pct": (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
            "duplicate_rows": int(df.duplicated().sum()),
            "numeric_stats": {},
            "issues": [],
        }

        required_cols = ["price", "area_sqft", "city", "state", "bedrooms"]
        for col in required_cols:
            if col not in df.columns:
                report["issues"].append(f"CRITICAL: Missing required column '{col}'")
            elif df[col].isnull().any():
                report["issues"].append(f"WARNING: Required column '{col}' has nulls")

        for col in ["price", "area_sqft", "bedrooms"]:
            if col in df.columns:
                s = df[col].dropna()
                report["numeric_stats"][col] = {
                    "min": float(s.min()),
                    "max": float(s.max()),
                    "mean": float(s.mean()),
                    "median": float(s.median()),
                    "std": float(s.std()),
                }

        if "price" in df.columns:
            neg_prices = (df["price"] <= 0).sum()
            if neg_prices > 0:
                report["issues"].append(f"WARNING: {neg_prices} non-positive price values found")

        if "area_sqft" in df.columns:
            neg_area = (df["area_sqft"] <= 0).sum()
            if neg_area > 0:
                report["issues"].append(f"WARNING: {neg_area} non-positive area values found")

        if not report["issues"]:
            report["issues"].append("No critical issues found")

        logger.info(f"Validation complete. Issues: {len(report['issues'])}")
        return report


# ---------------------------------------------------------------------------
# DataCleaner
# ---------------------------------------------------------------------------

class DataCleaner:
    """Cleans the housing dataframe."""

    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove exact duplicate rows."""
        before = len(df)
        df = df.drop_duplicates().reset_index(drop=True)
        removed = before - len(df)
        logger.info(f"Removed {removed:,} duplicate rows. Remaining: {len(df):,}")
        return df

    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fill missing values using sensible strategies."""
        logger.info("Handling missing values...")
        df = df.copy()

        # Numeric columns: fill with median
        numeric_cols = ["bathrooms", "floor_number", "total_floors",
                        "age_years", "parking", "amenities_score"]
        for col in numeric_cols:
            if col in df.columns and df[col].isnull().any():
                median_val = df[col].median()
                df[col].fillna(median_val, inplace=True)
                logger.debug(f"  {col}: filled {df[col].isnull().sum()} nulls with median={median_val:.2f}")

        # Categorical columns: fill with mode
        cat_cols = ["furnishing", "facing", "locality"]
        for col in cat_cols:
            if col in df.columns and df[col].isnull().any():
                mode_val = df[col].mode()[0]
                df[col].fillna(mode_val, inplace=True)

        logger.info(f"Missing values after cleaning: {df.isnull().sum().sum()}")
        return df

    def remove_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove extreme outliers using IQR method on price and area_sqft."""
        logger.info("Removing outliers...")
        before = len(df)
        df = df.copy()

        for col in ["price", "area_sqft", "price_per_sqft"]:
            if col not in df.columns:
                continue
            Q1 = df[col].quantile(0.01)
            Q3 = df[col].quantile(0.99)
            IQR = Q3 - Q1
            lower = Q1 - 3.0 * IQR
            upper = Q3 + 3.0 * IQR
            df = df[(df[col] >= lower) & (df[col] <= upper)]

        df = df.reset_index(drop=True)
        removed = before - len(df)
        logger.info(f"Removed {removed:,} outlier rows. Remaining: {len(df):,}")
        return df

    def standardize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize data types and string casing."""
        logger.info("Standardizing columns...")
        df = df.copy()

        # String columns: strip whitespace, title case
        str_cols = ["city", "state", "locality", "property_type", "furnishing", "facing"]
        for col in str_cols:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()

        # Numeric type enforcement
        int_cols = ["bedrooms", "bathrooms", "floor_number", "total_floors",
                    "age_years", "parking"]
        for col in int_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

        float_cols = ["area_sqft", "price", "price_per_sqft", "amenities_score"]
        for col in float_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # listing_date to datetime
        if "listing_date" in df.columns:
            df["listing_date"] = pd.to_datetime(df["listing_date"], errors="coerce")

        logger.info("Column standardization complete.")
        return df


# ---------------------------------------------------------------------------
# FeatureEngineer
# ---------------------------------------------------------------------------

class FeatureEngineer:
    """Creates derived features for model training."""

    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate all engineered features."""
        logger.info("Engineering features...")
        df = df.copy()

        # Recompute price_per_sqft
        if "price" in df.columns and "area_sqft" in df.columns:
            df["price_per_sqft"] = (df["price"] / df["area_sqft"]).round(2)

        # BHK category
        df["bhk_category"] = df["bedrooms"].map({
            1: "1BHK", 2: "2BHK", 3: "3BHK", 4: "4BHK", 5: "5BHK+"
        }).fillna("Other")

        # Size category based on area
        df["size_category"] = pd.cut(
            df["area_sqft"],
            bins=[0, 600, 1000, 1500, 2500, float("inf")],
            labels=["Micro", "Small", "Medium", "Large", "Ultra-Large"]
        ).astype(str)

        # Bath-bed ratio
        df["bath_bed_ratio"] = (df["bathrooms"] / df["bedrooms"].replace(0, 1)).round(2)

        # Price category
        df["price_category"] = pd.qcut(
            df["price"], q=5,
            labels=["Very Low", "Low", "Medium", "High", "Very High"]
        ).astype(str)

        # Affordability tier based on price_per_sqft
        def affordability(ppsf):
            if ppsf < 3000:
                return "Budget"
            elif ppsf < 6000:
                return "Affordable"
            elif ppsf < 10000:
                return "Mid-Range"
            elif ppsf < 20000:
                return "Premium"
            else:
                return "Luxury"
        df["affordability_tier"] = df["price_per_sqft"].apply(affordability)

        # Locality average price
        locality_avg = df.groupby("locality")["price"].transform("mean")
        df["locality_avg_price"] = locality_avg.round(2)

        # City rank by median price_per_sqft (1 = most expensive)
        city_median = df.groupby("city")["price_per_sqft"].median()
        city_rank = city_median.rank(ascending=False, method="min").astype(int)
        df["city_rank"] = df["city"].map(city_rank)

        # State rank by median price_per_sqft
        state_median = df.groupby("state")["price_per_sqft"].median()
        state_rank = state_median.rank(ascending=False, method="min").astype(int)
        df["state_rank"] = df["state"].map(state_rank)

        # Age group
        df["age_group"] = pd.cut(
            df["age_years"],
            bins=[-1, 2, 5, 10, 20, 100],
            labels=["New", "Recent", "Established", "Old", "Very Old"]
        ).astype(str)

        # Floor ratio
        df["floor_ratio"] = (df["floor_number"] / df["total_floors"].replace(0, 1)).round(3)

        # Listing year/month
        if "listing_date" in df.columns and pd.api.types.is_datetime64_any_dtype(df["listing_date"]):
            df["listing_year"] = df["listing_date"].dt.year
            df["listing_month"] = df["listing_date"].dt.month

        logger.info(f"Feature engineering complete. Total columns: {len(df.columns)}")
        return df


# ---------------------------------------------------------------------------
# ModelPreprocessor
# ---------------------------------------------------------------------------

class ModelPreprocessor:
    """Fits and applies a sklearn ColumnTransformer for model-ready data."""

    def __init__(self):
        self.pipeline = None
        self.feature_names = None
        self.target_col = "price"
        self.numeric_features = []
        self.categorical_features = []

    def _get_feature_cols(self, df: pd.DataFrame, target_col: str):
        exclude = [target_col, "id", "listing_date", "locality"]
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
        num_cols = [c for c in num_cols if c not in exclude]
        cat_cols = [c for c in cat_cols if c not in exclude]
        return num_cols, cat_cols

    def fit_transform(self, df: pd.DataFrame, target_col: str = "price"):
        """Fit the preprocessor and transform. Returns (X, y, feature_names)."""
        logger.info("Fitting ModelPreprocessor...")
        self.target_col = target_col
        y = df[target_col].values

        num_cols, cat_cols = self._get_feature_cols(df, target_col)
        self.numeric_features = num_cols
        self.categorical_features = cat_cols

        logger.info(f"  Numeric features ({len(num_cols)}): {num_cols[:5]}...")
        logger.info(f"  Categorical features ({len(cat_cols)}): {cat_cols[:5]}...")

        num_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ])
        cat_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ])

        transformers = []
        if num_cols:
            transformers.append(("num", num_pipeline, num_cols))
        if cat_cols:
            transformers.append(("cat", cat_pipeline, cat_cols))

        self.pipeline = ColumnTransformer(transformers=transformers)
        X = self.pipeline.fit_transform(df[num_cols + cat_cols])

        # Build feature names
        feature_names = list(num_cols)
        if cat_cols:
            ohe = self.pipeline.named_transformers_["cat"]["encoder"]
            cat_feature_names = ohe.get_feature_names_out(cat_cols).tolist()
            feature_names.extend(cat_feature_names)
        self.feature_names = feature_names

        logger.info(f"ModelPreprocessor fitted. Output shape: {X.shape}")
        return X, y, feature_names

    def transform(self, df: pd.DataFrame):
        """Transform new data using the fitted pipeline."""
        if self.pipeline is None:
            raise RuntimeError("ModelPreprocessor not fitted. Call fit_transform first.")
        all_feature_cols = self.numeric_features + self.categorical_features
        return self.pipeline.transform(df[all_feature_cols])

    def save(self, path: str):
        """Save preprocessor to disk."""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(self, f)
        logger.info(f"Preprocessor saved to: {path}")

    @classmethod
    def load(cls, path: str):
        """Load preprocessor from disk."""
        with open(path, "rb") as f:
            obj = pickle.load(f)
        logger.info(f"Preprocessor loaded from: {path}")
        return obj


# ---------------------------------------------------------------------------
# Full Pipeline Runner
# ---------------------------------------------------------------------------

def run_full_pipeline(raw_data_path: str, processed_dir: str) -> dict:
    """
    Run the complete data pipeline from raw CSV to processed artifacts.
    Returns a stats dictionary.
    """
    logger.info("=" * 60)
    logger.info("RUNNING FULL DATA PIPELINE")
    logger.info("=" * 60)

    os.makedirs(processed_dir, exist_ok=True)
    base_dir = os.path.dirname(os.path.dirname(processed_dir))
    metadata_dir = os.path.join(base_dir, "data", "metadata")
    artifacts_dir = os.path.join(base_dir, "artifacts", "models")
    os.makedirs(metadata_dir, exist_ok=True)
    os.makedirs(artifacts_dir, exist_ok=True)

    # Step 1: Load
    loader = DataLoader()
    df = loader.load_raw_data(raw_data_path)
    validation_report = loader.validate_data(df)

    # Step 2: Clean
    cleaner = DataCleaner()
    df = cleaner.remove_duplicates(df)
    df = cleaner.handle_missing_values(df)
    df = cleaner.standardize_columns(df)
    df = cleaner.remove_outliers(df)

    # Step 3: Feature Engineering
    fe = FeatureEngineer()
    df = fe.engineer_features(df)

    # Step 4: Save processed CSV
    processed_path = os.path.join(processed_dir, "india_housing_processed.csv")
    df.to_csv(processed_path, index=False)
    logger.info(f"Processed data saved to: {processed_path}")

    # Step 5: Fit & save preprocessor
    preprocessor = ModelPreprocessor()
    X, y, feature_names = preprocessor.fit_transform(df, target_col="price")
    preprocessor_path = os.path.join(artifacts_dir, "preprocessor.pkl")
    preprocessor.save(preprocessor_path)

    # Step 6: Save dataset metadata
    metadata = {
        "generated_at": datetime.now().isoformat(),
        "raw_data_path": raw_data_path,
        "processed_data_path": processed_path,
        "total_records_raw": validation_report["total_records"],
        "total_records_processed": len(df),
        "total_columns_raw": validation_report["total_columns"],
        "total_columns_processed": len(df.columns),
        "cities_covered": int(df["city"].nunique()),
        "states_covered": int(df["state"].nunique()),
        "feature_count": len(feature_names),
        "numeric_features": preprocessor.numeric_features,
        "categorical_features": preprocessor.categorical_features,
        "feature_names": feature_names,
        "price_stats": {
            "min": float(df["price"].min()),
            "max": float(df["price"].max()),
            "mean": float(df["price"].mean()),
            "median": float(df["price"].median()),
            "std": float(df["price"].std()),
        },
        "area_stats": {
            "min": float(df["area_sqft"].min()),
            "max": float(df["area_sqft"].max()),
            "mean": float(df["area_sqft"].mean()),
            "median": float(df["area_sqft"].median()),
        },
        "property_type_distribution": df["property_type"].value_counts().to_dict(),
        "bedroom_distribution": df["bedrooms"].value_counts().sort_index().to_dict(),
        "city_distribution": df["city"].value_counts().to_dict(),
        "state_distribution": df["state"].value_counts().to_dict(),
        "validation_report": validation_report,
    }

    metadata_path = os.path.join(metadata_dir, "dataset_info.json")
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2, default=str)
    logger.info(f"Dataset metadata saved to: {metadata_path}")

    # Build stats return dict
    stats = {
        "records_raw": validation_report["total_records"],
        "records_processed": len(df),
        "features_engineered": len(df.columns),
        "ml_features": len(feature_names),
        "cities": int(df["city"].nunique()),
        "states": int(df["state"].nunique()),
        "processed_path": processed_path,
        "preprocessor_path": preprocessor_path,
        "metadata_path": metadata_path,
        "price_range_min": float(df["price"].min()),
        "price_range_max": float(df["price"].max()),
        "price_mean": float(df["price"].mean()),
    }

    # Print summary
    print("\n" + "="*60)
    print("PIPELINE SUMMARY")
    print("="*60)
    print(f"Raw records loaded    : {stats['records_raw']:,}")
    print(f"Processed records     : {stats['records_processed']:,}")
    print(f"Original features     : {validation_report['total_columns']}")
    print(f"Engineered features   : {stats['features_engineered']}")
    print(f"ML features (encoded) : {stats['ml_features']}")
    print(f"Cities covered        : {stats['cities']}")
    print(f"States covered        : {stats['states']}")
    print(f"Price range           : ₹{stats['price_range_min']:,.0f} - ₹{stats['price_range_max']:,.0f}")
    print(f"Mean price            : ₹{stats['price_mean']:,.0f}")
    print(f"\nOutput files:")
    print(f"  Processed CSV  : {stats['processed_path']}")
    print(f"  Preprocessor   : {stats['preprocessor_path']}")
    print(f"  Metadata JSON  : {stats['metadata_path']}")
    print("="*60)

    return stats


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    BASE_DIR = r"c:\Users\PRANAV KARTHIK V\Downloads\HousePrice AI"
    RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "india_housing_data.csv")
    PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

    stats = run_full_pipeline(RAW_DATA_PATH, PROCESSED_DIR)

    # Create national coverage report
    metadata_dir = os.path.join(BASE_DIR, "data", "metadata")
    raw_df = pd.read_csv(RAW_DATA_PATH)

    coverage_report = {
        "report_generated_at": datetime.now().isoformat(),
        "dataset_name": "India Housing Dataset",
        "total_records": int(len(raw_df)),
        "total_cities": int(raw_df["city"].nunique()),
        "total_states": int(raw_df["state"].nunique()),
        "city_coverage": raw_df["city"].value_counts().to_dict(),
        "state_coverage": raw_df["state"].value_counts().to_dict(),
        "tier_distribution": {},
        "price_by_city": raw_df.groupby("city")["price"].agg(["mean", "median", "min", "max"]).round(2).to_dict(),
        "price_per_sqft_by_city": raw_df.groupby("city")["price_per_sqft"].agg(["mean", "median"]).round(2).to_dict(),
        "property_type_distribution": raw_df["property_type"].value_counts().to_dict(),
        "bedroom_distribution": raw_df["bedrooms"].value_counts().sort_index().to_dict(),
        "furnishing_distribution": raw_df["furnishing"].value_counts(dropna=False).to_dict(),
        "listing_year_distribution": {},
    }

    # Listing year dist
    try:
        raw_df["listing_year"] = pd.to_datetime(raw_df["listing_date"]).dt.year
        coverage_report["listing_year_distribution"] = raw_df["listing_year"].value_counts().sort_index().to_dict()
    except Exception:
        pass

    coverage_path = os.path.join(metadata_dir, "national_coverage_report.json")
    with open(coverage_path, "w") as f:
        json.dump(coverage_report, f, indent=2, default=str)
    print(f"\nNational coverage report saved to: {coverage_path}")
