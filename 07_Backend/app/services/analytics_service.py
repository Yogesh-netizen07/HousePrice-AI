"""Analytics service — produces chart-ready data for the frontend."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


# ------------------------------------------------------------------ #
# helpers                                                             #
# ------------------------------------------------------------------ #

def _safe_float(val: Any) -> float:
    try:
        return float(val)
    except (TypeError, ValueError):
        return 0.0


# ------------------------------------------------------------------ #
# public API                                                          #
# ------------------------------------------------------------------ #

def compute_price_distribution(df: pd.DataFrame) -> Dict[str, Any]:
    """Histogram data for Plotly price distribution chart."""
    if df.empty or "price" not in df.columns:
        return {"bins": [], "counts": [], "title": "Price Distribution"}

    prices = df["price"].dropna()
    counts, bin_edges = np.histogram(prices, bins=30)
    bin_centres = ((bin_edges[:-1] + bin_edges[1:]) / 2).tolist()

    return {
        "type": "histogram",
        "title": "Price Distribution (₹)",
        "x": bin_centres,
        "y": counts.tolist(),
        "xlabel": "Price (₹)",
        "ylabel": "Number of Properties",
    }


def compute_state_comparison(df: pd.DataFrame) -> Dict[str, Any]:
    """Bar chart data comparing avg price across states."""
    if df.empty or "state" not in df.columns or "price" not in df.columns:
        return {"states": [], "avg_prices": [], "title": "State-wise Average Price"}

    state_avg = (
        df.groupby("state")["price"]
        .mean()
        .sort_values(ascending=False)
        .reset_index()
    )

    return {
        "type": "bar",
        "title": "Average Property Price by State",
        "x": state_avg["state"].tolist(),
        "y": state_avg["price"].round(0).tolist(),
        "xlabel": "State",
        "ylabel": "Average Price (₹)",
    }


def compute_city_heatmap(df: pd.DataFrame) -> Dict[str, Any]:
    """Scatter-geo / choropleth data for Plotly India map."""
    if df.empty or "city" not in df.columns or "price" not in df.columns:
        return {"cities": [], "prices": [], "title": "City Price Heatmap"}

    city_stats = (
        df.groupby("city")["price"]
        .agg(["mean", "count"])
        .rename(columns={"mean": "avg_price", "count": "total"})
        .reset_index()
    )

    return {
        "type": "city_heatmap",
        "title": "City-wise Average Price Heatmap",
        "cities": city_stats["city"].tolist(),
        "avg_prices": city_stats["avg_price"].round(0).tolist(),
        "counts": city_stats["total"].tolist(),
    }


def compute_correlation_matrix(df: pd.DataFrame) -> Dict[str, Any]:
    """Correlation matrix for numeric features."""
    numeric_cols = [
        c for c in ["price", "area_sqft", "bedrooms", "bathrooms", "age_years",
                    "floor_number", "amenities_score", "price_per_sqft", "parking"]
        if c in df.columns
    ]
    if len(numeric_cols) < 2:
        return {"columns": [], "matrix": [], "title": "Correlation Matrix"}

    corr = df[numeric_cols].corr().round(3)
    return {
        "type": "heatmap",
        "title": "Feature Correlation Matrix",
        "columns": numeric_cols,
        "matrix": corr.values.tolist(),
    }


def compute_bhk_analysis(
    df: pd.DataFrame,
    filters: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """BHK (bedroom) vs price box-plot data."""
    if df.empty or "bedrooms" not in df.columns or "price" not in df.columns:
        return {"bhk_values": [], "data": [], "title": "BHK vs Price Analysis"}

    if filters:
        if filters.get("state") and "state" in df.columns:
            df = df[df["state"].str.lower() == filters["state"].lower()]
        if filters.get("city") and "city" in df.columns:
            df = df[df["city"].str.lower() == filters["city"].lower()]

    result = []
    for bhk in sorted(df["bedrooms"].dropna().unique()):
        grp = df[df["bedrooms"] == bhk]["price"].dropna()
        if grp.empty:
            continue
        result.append(
            {
                "bhk": int(bhk),
                "count": int(len(grp)),
                "avg": float(grp.mean()),
                "median": float(grp.median()),
                "min": float(grp.min()),
                "max": float(grp.max()),
                "q1": float(grp.quantile(0.25)),
                "q3": float(grp.quantile(0.75)),
            }
        )

    return {
        "type": "boxplot",
        "title": "BHK Configuration vs Price",
        "data": result,
        "xlabel": "Number of Bedrooms (BHK)",
        "ylabel": "Price (₹)",
    }


def compute_market_insights(df: pd.DataFrame) -> List[str]:
    """Return a list of human-readable market insight strings."""
    if df.empty:
        return ["No data available for insights."]

    insights: List[str] = []

    if "price" in df.columns:
        avg = df["price"].mean()
        med = df["price"].median()
        insights.append(
            f"The average property price across India is ₹{avg:,.0f}, "
            f"with a median of ₹{med:,.0f}."
        )

    if "state" in df.columns and "price" in df.columns:
        state_avg = df.groupby("state")["price"].mean()
        most_exp = state_avg.idxmax()
        most_aff = state_avg.idxmin()
        insights.append(
            f"Most expensive state: {most_exp} (avg ₹{state_avg[most_exp]:,.0f})."
        )
        insights.append(
            f"Most affordable state: {most_aff} (avg ₹{state_avg[most_aff]:,.0f})."
        )

    if "city" in df.columns and "price" in df.columns:
        city_avg = df.groupby("city")["price"].mean()
        top_city = city_avg.idxmax()
        bot_city = city_avg.idxmin()
        insights.append(
            f"Highest priced city: {top_city} (avg ₹{city_avg[top_city]:,.0f})."
        )
        insights.append(
            f"Most affordable city: {bot_city} (avg ₹{city_avg[bot_city]:,.0f})."
        )

    if "area_sqft" in df.columns and "price" in df.columns:
        avg_ppsf = (df["price"] / df["area_sqft"].replace(0, np.nan)).mean()
        insights.append(
            f"National average price per sq-ft: ₹{avg_ppsf:,.0f}."
        )

    if "bedrooms" in df.columns:
        popular_bhk = int(df["bedrooms"].mode().iloc[0])
        insights.append(f"Most popular configuration: {popular_bhk} BHK.")

    return insights


def compute_affordability_distribution(df: pd.DataFrame) -> Dict[str, Any]:
    """Categorise properties into affordability tiers."""
    if df.empty or "price" not in df.columns:
        return {"tiers": [], "counts": [], "title": "Affordability Distribution"}

    tiers = {
        "< 25L": (0, 2_500_000),
        "25L-50L": (2_500_000, 5_000_000),
        "50L-1Cr": (5_000_000, 10_000_000),
        "1Cr-2Cr": (10_000_000, 20_000_000),
        "2Cr-5Cr": (20_000_000, 50_000_000),
        "> 5Cr": (50_000_000, float("inf")),
    }

    tier_counts = []
    for label, (lo, hi) in tiers.items():
        count = int(((df["price"] >= lo) & (df["price"] < hi)).sum())
        tier_counts.append({"tier": label, "count": count, "lo": lo, "hi": hi})

    return {
        "type": "pie",
        "title": "Property Affordability Distribution",
        "tiers": [t["tier"] for t in tier_counts],
        "counts": [t["count"] for t in tier_counts],
    }


class AnalyticsService:
    compute_price_distribution = staticmethod(compute_price_distribution)
    compute_state_comparison = staticmethod(compute_state_comparison)
    compute_city_heatmap = staticmethod(compute_city_heatmap)
    compute_correlation_matrix = staticmethod(compute_correlation_matrix)
    compute_bhk_analysis = staticmethod(compute_bhk_analysis)
    compute_market_insights = staticmethod(compute_market_insights)
    compute_affordability_distribution = staticmethod(compute_affordability_distribution)

