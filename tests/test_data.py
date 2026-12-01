"""
Test suite for HousePriceAI datasets and data preprocessing.
"""
import os
import unittest
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "india_housing_data.csv")
PROCESSED_PATH = os.path.join(BASE_DIR, "data", "processed", "india_housing_processed.csv")


class TestHousingData(unittest.TestCase):

    def test_raw_data_exists(self):
        self.assertTrue(os.path.exists(RAW_PATH), f"Raw data missing at {RAW_PATH}")

    def test_processed_data_exists(self):
        self.assertTrue(os.path.exists(PROCESSED_PATH), f"Processed data missing at {PROCESSED_PATH}")

    def test_raw_data_volume_and_columns(self):
        df = pd.read_csv(RAW_PATH)
        self.assertGreaterEqual(len(df), 10000, "Dataset should have at least 10,000 records")
        required_cols = ["city", "state", "price", "area_sqft", "bedrooms", "bathrooms", "property_type"]
        for col in required_cols:
            self.assertIn(col, df.columns, f"Required column '{col}' missing from raw dataset")

    def test_geographic_coverage(self):
        df = pd.read_csv(RAW_PATH)
        cities_count = df["city"].nunique()
        states_count = df["state"].nunique()
        self.assertGreaterEqual(cities_count, 50, f"Expected at least 50 cities, found {cities_count}")
        self.assertGreaterEqual(states_count, 20, f"Expected at least 20 states, found {states_count}")

    def test_price_and_area_validity(self):
        df = pd.read_csv(RAW_PATH)
        self.assertTrue((df["price"] > 0).all(), "All property prices must be positive")
        self.assertTrue((df["area_sqft"] > 0).all(), "All property areas must be positive")
        self.assertTrue((df["bedrooms"] >= 1).all(), "All properties must have at least 1 bedroom")

    def test_processed_data_cleanliness(self):
        df = pd.read_csv(PROCESSED_PATH)
        self.assertFalse(df["price"].isnull().any(), "Target 'price' must not contain any NaNs")
        self.assertFalse(df["area_sqft"].isnull().any(), "Feature 'area_sqft' must not contain any NaNs")
        self.assertFalse(df["city"].isnull().any(), "Feature 'city' must not contain any NaNs")
        self.assertFalse(df["state"].isnull().any(), "Feature 'state' must not contain any NaNs")


if __name__ == "__main__":
    unittest.main()
