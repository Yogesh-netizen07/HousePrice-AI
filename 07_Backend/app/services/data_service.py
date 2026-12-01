"""Data service for HousePriceAI — loads and caches the housing CSV."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

# pyrefly: ignore[missing-import]
from ..core.config import (
    COVERAGE_REPORT_PATH,
    DATASET_INFO_PATH,
    RAW_DATA_PATH,
)

logger = logging.getLogger(__name__)


class DataService:
    """Singleton that owns the in-memory housing dataset."""

    _instance: Optional["DataService"] = None

    # ------------------------------------------------------------------ #
    # construction                                                         #
    # ------------------------------------------------------------------ #

    def __init__(self) -> None:
        self._df: Optional[pd.DataFrame] = None
        self.is_loaded: bool = False
        self.error: Optional[str] = None
        self.record_count: int = 0
        self._load()

    @classmethod
    def get_instance(cls) -> "DataService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # ------------------------------------------------------------------ #
    # private helpers                                                      #
    # ------------------------------------------------------------------ #

    def _load(self) -> None:
        try:
            if not RAW_DATA_PATH.exists():
                self.error = f"Data file not found: {RAW_DATA_PATH}"
                logger.warning(self.error)
                return

            df = pd.read_csv(RAW_DATA_PATH)
            df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

            # Normalise mandatory columns
            rename_map: Dict[str, str] = {}
            col_set = set(df.columns)
            for cand, target in [
                ("price_inr", "price"),
                ("price_(inr)", "price"),
                ("area_sqft", "area_sqft"),
                ("area", "area_sqft"),
                ("bhk", "bedrooms"),
                ("bedrooms", "bedrooms"),
                ("city", "city"),
                ("state", "state"),
                ("property_type", "property_type"),
                ("furnishing_status", "furnishing"),
                ("furnishing", "furnishing"),
                ("age_of_property", "age_years"),
                ("age_years", "age_years"),
            ]:
                if cand in col_set and target not in col_set:
                    rename_map[cand] = target

            df = df.rename(columns=rename_map)

            # Drop rows missing critical columns
            critical = [c for c in ["price", "city", "state", "area_sqft", "bedrooms"] if c in df.columns]
            df = df.dropna(subset=critical)

            # Derived column
            if "price" in df.columns and "area_sqft" in df.columns:
                df["price_per_sqft"] = df["price"] / df["area_sqft"].replace(0, np.nan)

            self._df = df
            self.is_loaded = True
            self.record_count = len(df)
            logger.info("DataService loaded %d records from %s", self.record_count, RAW_DATA_PATH)

        except Exception as exc:  # noqa: BLE001
            self.error = str(exc)
            logger.error("DataService load error: %s", exc, exc_info=True)

    # ------------------------------------------------------------------ #
    # public data accessors                                               #
    # ------------------------------------------------------------------ #

    def get_all_data(self) -> pd.DataFrame:
        return self._df if self._df is not None else pd.DataFrame()

    def get_states(self) -> List[str]:
        if self._df is None or "state" not in self._df.columns:
            return []
        return sorted(self._df["state"].dropna().unique().tolist())

    def get_cities(self, state: Optional[str] = None) -> List[str]:
        if self._df is None or "city" not in self._df.columns:
            return []
        df = self._df
        if state:
            df = df[df["state"].str.lower() == state.lower()]
        return sorted(df["city"].dropna().unique().tolist())

    # ------------------------------------------------------------------ #
    # statistics                                                          #
    # ------------------------------------------------------------------ #

    def get_state_stats(self) -> List[Dict[str, Any]]:
        if self._df is None:
            return []
        df = self._df
        results = []
        for state, grp in df.groupby("state"):
            cities = grp["city"].nunique() if "city" in grp.columns else 0
            avg_ppsf = float(grp["price_per_sqft"].mean()) if "price_per_sqft" in grp.columns else 0.0
            results.append(
                {
                    "state": state,
                    "total_properties": int(len(grp)),
                    "avg_price": float(grp["price"].mean()),
                    "median_price": float(grp["price"].median()),
                    "min_price": float(grp["price"].min()),
                    "max_price": float(grp["price"].max()),
                    "cities_count": int(cities),
                    "avg_price_per_sqft": avg_ppsf,
                }
            )
        return sorted(results, key=lambda x: x["avg_price"], reverse=True)

    def get_city_stats(self, state: Optional[str] = None) -> List[Dict[str, Any]]:
        if self._df is None:
            return []
        df = self._df
        if state:
            df = df[df["state"].str.lower() == state.lower()]

        results = []
        group_cols = ["city", "state"] if "state" in df.columns else ["city"]
        for keys, grp in df.groupby(group_cols):
            if isinstance(keys, str):
                city, st = keys, ""
            else:
                city, st = keys[0], keys[1] if len(keys) > 1 else ""

            avg_ppsf = float(grp["price_per_sqft"].mean()) if "price_per_sqft" in grp.columns else 0.0
            avg_area = float(grp["area_sqft"].mean()) if "area_sqft" in grp.columns else 0.0
            pop_type = "Apartment"
            if "property_type" in grp.columns:
                vc = grp["property_type"].value_counts()
                if not vc.empty:
                    pop_type = str(vc.index[0])

            results.append(
                {
                    "city": city,
                    "state": st,
                    "total_properties": int(len(grp)),
                    "avg_price": float(grp["price"].mean()),
                    "median_price": float(grp["price"].median()),
                    "min_price": float(grp["price"].min()),
                    "max_price": float(grp["price"].max()),
                    "avg_price_per_sqft": avg_ppsf,
                    "avg_area_sqft": avg_area,
                    "popular_property_type": pop_type,
                }
            )
        return sorted(results, key=lambda x: x["avg_price"], reverse=True)

    def get_overview_stats(self) -> Dict[str, Any]:
        if self._df is None:
            return self._empty_overview()
        df = self._df

        city_avg = df.groupby("city")["price"].mean() if "city" in df.columns else pd.Series(dtype=float)
        most_expensive = str(city_avg.idxmax()) if not city_avg.empty else "N/A"
        most_affordable = str(city_avg.idxmin()) if not city_avg.empty else "N/A"
        avg_ppsf = float(df["price_per_sqft"].mean()) if "price_per_sqft" in df.columns else 0.0

        # Try to load last_updated from metadata
        last_updated = "N/A"
        if DATASET_INFO_PATH.exists():
            try:
                info = json.loads(DATASET_INFO_PATH.read_text())
                last_updated = info.get("generated_date", last_updated)
            except Exception:
                pass

        return {
            "total_records": int(len(df)),
            "total_states": int(df["state"].nunique()) if "state" in df.columns else 0,
            "total_cities": int(df["city"].nunique()) if "city" in df.columns else 0,
            "avg_price_india": float(df["price"].mean()),
            "median_price_india": float(df["price"].median()),
            "min_price_india": float(df["price"].min()),
            "max_price_india": float(df["price"].max()),
            "avg_price_per_sqft_india": avg_ppsf,
            "most_expensive_city": most_expensive,
            "most_affordable_city": most_affordable,
            "dataset_source": "India Housing Dataset",
            "last_updated": last_updated,
        }

    @staticmethod
    def _empty_overview() -> Dict[str, Any]:
        return {
            "total_records": 0,
            "total_states": 0,
            "total_cities": 0,
            "avg_price_india": 0.0,
            "median_price_india": 0.0,
            "min_price_india": 0.0,
            "max_price_india": 0.0,
            "avg_price_per_sqft_india": 0.0,
            "most_expensive_city": "N/A",
            "most_affordable_city": "N/A",
            "dataset_source": "India Housing Dataset",
            "last_updated": "N/A",
        }

    def get_coverage_report(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {}
        if COVERAGE_REPORT_PATH.exists():
            try:
                data = json.loads(COVERAGE_REPORT_PATH.read_text())
            except Exception:
                pass

        # Ensure states list exists for the frontend table
        if "states" not in data and self._df is not None:
            states_list = []
            for state, grp in self._df.groupby("state"):
                states_list.append({
                    "state": str(state),
                    "records": int(len(grp)),
                    "cities": int(grp["city"].nunique()) if "city" in grp.columns else 0,
                    "avg_price": float(grp["price"].median()) if "price" in grp.columns else 0.0
                })
            data["states"] = sorted(states_list, key=lambda x: x["records"], reverse=True)
            data["states_covered"] = len(states_list)
            data["cities_covered"] = int(self._df["city"].nunique()) if "city" in self._df.columns else 0
        return data

    # State and Union Territory geographic centres for Pan-India map (36 entities)
    _STATE_COORDS: Dict[str, Dict[str, float]] = {
        "Andaman and Nicobar Islands": {"lat": 11.7401, "lon": 92.6586},
        "Andhra Pradesh":              {"lat": 15.9129, "lon": 79.7400},
        "Arunachal Pradesh":           {"lat": 28.2180, "lon": 94.7278},
        "Assam":                       {"lat": 26.2006, "lon": 92.9376},
        "Bihar":                       {"lat": 25.0961, "lon": 85.3131},
        "Chandigarh":                  {"lat": 30.7333, "lon": 76.7794},
        "Chhattisgarh":                {"lat": 21.2787, "lon": 81.8661},
        "Dadra and Nagar Haveli and Daman and Diu": {"lat": 20.4283, "lon": 72.8397},
        "Delhi":                       {"lat": 28.6139, "lon": 77.2090},
        "Goa":                         {"lat": 15.2993, "lon": 74.1240},
        "Gujarat":                     {"lat": 22.2587, "lon": 71.1924},
        "Haryana":                     {"lat": 29.0588, "lon": 76.0856},
        "Himachal Pradesh":            {"lat": 31.1048, "lon": 77.1734},
        "Jammu and Kashmir":           {"lat": 33.7782, "lon": 76.5762},
        "Jharkhand":                   {"lat": 23.6102, "lon": 85.2799},
        "Karnataka":                   {"lat": 15.3173, "lon": 75.7139},
        "Kerala":                      {"lat": 10.8505, "lon": 76.2711},
        "Ladakh":                      {"lat": 34.1526, "lon": 77.5771},
        "Lakshadweep":                 {"lat": 10.5667, "lon": 72.6417},
        "Madhya Pradesh":              {"lat": 22.9734, "lon": 78.6569},
        "Maharashtra":                 {"lat": 19.7515, "lon": 75.7139},
        "Manipur":                     {"lat": 24.6637, "lon": 93.9063},
        "Meghalaya":                   {"lat": 25.4670, "lon": 91.3662},
        "Mizoram":                     {"lat": 23.1645, "lon": 92.9376},
        "Nagaland":                    {"lat": 26.1584, "lon": 94.5624},
        "Odisha":                      {"lat": 20.9517, "lon": 85.0985},
        "Puducherry":                  {"lat": 11.9416, "lon": 79.8083},
        "Punjab":                      {"lat": 31.1471, "lon": 75.3412},
        "Rajasthan":                   {"lat": 27.0238, "lon": 74.2179},
        "Sikkim":                      {"lat": 27.5330, "lon": 88.5122},
        "Tamil Nadu":                  {"lat": 11.1271, "lon": 78.6569},
        "Telangana":                   {"lat": 18.1124, "lon": 79.0193},
        "Tripura":                     {"lat": 23.9408, "lon": 91.9882},
        "Uttar Pradesh":               {"lat": 26.8467, "lon": 80.9462},
        "Uttarakhand":                 {"lat": 30.0668, "lon": 79.0193},
        "West Bengal":                 {"lat": 22.9868, "lon": 87.8550},
    }

    def get_analytics(
        self,
        state: Optional[str] = None,
        city: Optional[str] = None,
    ) -> Dict[str, Any]:
        if self._df is None:
            return {"error": "No data loaded"}
        df = self._df.copy()
        if state:
            df = df[df["state"].str.lower() == state.lower()]
        if city:
            df = df[df["city"].str.lower() == city.lower()]

        if len(df) == 0:
            return {
                "total_records": 0,
                "avg_price": 0.0,
                "median_price": 0.0,
                "std_price": 0.0,
                "avg_area_sqft": 0.0,
                "filters_applied": {"state": state, "city": city},
                "city_prices": {"cities": [], "prices": []},
                "property_type_dist": {"types": [], "counts": []},
                "price_distribution": {"values": []},
                "bhk_prices": {"bhk": [], "prices": []},
                "state_geo_data": [],
                "insights": [],
            }

        # --- City prices (top 20 by median) ---
        city_grp = (
            df.groupby("city")["price"].median().sort_values(ascending=False).head(20)
            if "city" in df.columns else pd.Series(dtype=float)
        )
        city_prices = {
            "cities": city_grp.index.tolist(),
            "prices": [round(v / 1_00_000, 2) for v in city_grp.values.tolist()],  # in lakhs
        }

        # --- Property type distribution ---
        if "property_type" in df.columns:
            pt_counts = df["property_type"].value_counts()
            prop_type_dist = {
                "types": pt_counts.index.tolist(),
                "counts": pt_counts.values.tolist(),
            }
        else:
            prop_type_dist = {"types": [], "counts": []}

        # --- Price distribution (sample up to 2000 values in lakhs) ---
        price_sample = df["price"].dropna().sample(min(2000, len(df)), random_state=42)
        price_dist = {"values": [round(v / 1_00_000, 2) for v in price_sample.tolist()]}

        # --- BHK vs median price ---
        if "bedrooms" in df.columns:
            bhk_grp = df.groupby("bedrooms")["price"].median().sort_index()
            bhk_prices = {
                "bhk": [int(b) for b in bhk_grp.index.tolist()],
                "prices": [round(v / 1_00_000, 2) for v in bhk_grp.values.tolist()],
            }
        else:
            bhk_prices = {"bhk": [], "prices": []}

        # --- State geo data for interactive India choropleth map ---
        state_geo: List[Dict[str, Any]] = []
        full_df = self._df  # always use full dataset for map
        if full_df is not None and "state" in full_df.columns:
            state_grp = full_df.groupby("state")
            for s_name, grp in state_grp:
                coords = self._STATE_COORDS.get(str(s_name), {"lat": 20.5937, "lon": 78.9629})
                mean_p = float(grp["price"].mean())
                med_p = float(grp["price"].median())
                avg_ppsf = float(grp["price_per_sqft"].mean()) if "price_per_sqft" in grp.columns else 0.0
                med_ppsf = float(grp["price_per_sqft"].median()) if "price_per_sqft" in grp.columns else 0.0
                cities_count = int(grp["city"].nunique()) if "city" in grp.columns else 0
                top_cities = []
                if "city" in grp.columns:
                    c_grp = (
                        grp.groupby("city")
                        .agg(avg_price=("price", "mean"), avg_ppsf=("price_per_sqft", "mean"), count=("price", "count"))
                        .sort_values("avg_price", ascending=False)
                        .head(3)
                    )
                    top_cities = [
                        {
                            "city": str(c_name),
                            "avg_price": round(float(row["avg_price"]), 2),
                            "avg_ppsf": round(float(row["avg_ppsf"]), 2),
                            "count": int(row["count"]),
                        }
                        for c_name, row in c_grp.iterrows()
                    ]
                state_geo.append({
                    "state": str(s_name),
                    "lat": coords["lat"],
                    "lon": coords["lon"],
                    "count": int(len(grp)),
                    "cities_count": cities_count,
                    "avg_price": round(med_p / 1_00_000, 2),
                    "mean_price_lakhs": round(mean_p / 1_00_000, 2),
                    "median_price_lakhs": round(med_p / 1_00_000, 2),
                    "avg_price_inr": round(mean_p, 2),
                    "median_price_inr": round(med_p, 2),
                    "avg_price_per_sqft": round(avg_ppsf, 2),
                    "median_price_per_sqft": round(med_ppsf, 2),
                    "top_cities": top_cities,
                })

        # --- Smart insights ---
        insights: List[str] = []
        if len(df) > 0:
            avg_p = df["price"].mean()
            med_p = df["price"].median()
            insights.append(
                f"Average property price: ₹{avg_p/1_00_000:.1f} Lakhs "
                f"(Median: ₹{med_p/1_00_000:.1f} Lakhs)"
            )
            if "city" in df.columns:
                top_city = df.groupby("city")["price"].median().idxmax()
                bot_city = df.groupby("city")["price"].median().idxmin()
                insights.append(f"Most expensive city: {top_city}")
                insights.append(f"Most affordable city: {bot_city}")
            if "state" in df.columns and not state:
                top_state = df.groupby("state")["price"].median().idxmax()
                insights.append(f"Highest priced state: {top_state}")
            if "bedrooms" in df.columns:
                common_bhk = int(df["bedrooms"].mode().iloc[0])
                insights.append(f"Most common configuration: {common_bhk} BHK")
            if "property_type" in df.columns:
                top_type = df["property_type"].value_counts().index[0]
                insights.append(f"Most listed property type: {top_type}")

        return {
            "total_records": int(len(df)),
            "avg_price": float(df["price"].mean()),
            "median_price": float(df["price"].median()),
            "std_price": float(df["price"].std()) if len(df) > 1 else 0.0,
            "avg_area_sqft": float(df["area_sqft"].mean()) if "area_sqft" in df.columns else 0.0,
            "filters_applied": {"state": state, "city": city},
            "city_prices": city_prices,
            "property_type_dist": prop_type_dist,
            "price_distribution": price_dist,
            "bhk_prices": bhk_prices,
            "state_geo_data": state_geo,
            "insights": insights,
        }

    def get_similar_properties(
        self,
        city: str,
        bedrooms: int,
        area_sqft: float,
        property_type: Optional[str] = None,
        max_results: int = 10,
    ) -> List[Dict[str, Any]]:
        if self._df is None:
            return []
        df = self._df.copy()

        # Filter by city (case-insensitive)
        if "city" in df.columns:
            df = df[df["city"].str.lower() == city.lower()]

        # Bedroom tolerance ±1
        if "bedrooms" in df.columns:
            df = df[df["bedrooms"].between(bedrooms - 1, bedrooms + 1)]

        # Area tolerance ±30 %
        if "area_sqft" in df.columns:
            df = df[df["area_sqft"].between(area_sqft * 0.7, area_sqft * 1.3)]

        if property_type and "property_type" in df.columns:
            pt_df = df[df["property_type"].str.lower() == property_type.lower()]
            if not pt_df.empty:
                df = pt_df

        df = df.head(max_results)
        return df.to_dict(orient="records")
