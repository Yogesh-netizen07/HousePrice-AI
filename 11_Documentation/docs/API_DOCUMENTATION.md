# API Documentation & Endpoint Specification

Base URL: `http://localhost:8000/api`  
Interactive Swagger Docs: `http://localhost:8000/api/docs`

---

## Endpoints

### 1. `GET /health`
Returns system health, timestamp, and loaded states of DataService and MLService singletons.
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-11-22T23:54:00.000000",
  "data_loaded": true,
  "models_loaded": true
}
```

### 2. `GET /overview`
Returns national macro summary metrics: total records, state and city counts, national median price, and average rate per square foot.

### 3. `GET /states`
Returns array of 28 Indian States with listing counts, average price, median price, price ranges, and city counts.

### 4. `GET /cities`
Query Parameters: `state` (optional string).  
Returns list of cities matching state filter with property statistics and predominant property type.

### 5. `GET /coverage`
Returns national geographical coverage report, audit metrics, and data distribution.

### 6. `GET /analytics`
Query Parameters: `state`, `city`.  
Returns chart-ready data for price distributions, BHK price comparisons, property type market share, and automated text insights.

### 7. `GET /models`
Returns leaderboard array containing metrics for all 5 evaluated machine learning models (MAE, RMSE, R², training time, CV R²).

### 8. `GET /best-model`
Returns configuration and metrics for the production-selected best regression model.

### 9. `GET /explainability`
Returns global SHAP feature importance array ranked by relative contribution with directional flags.

### 10. `POST /predict`
Generates property valuation, price/sqft, conformal prediction intervals, and city benchmark positioning.
**Request Body:**
```json
{
  "state": "Maharashtra",
  "city": "Mumbai",
  "property_type": "Apartment",
  "bedrooms": 3,
  "bathrooms": 3,
  "area_sqft": 1400.0,
  "furnishing": "Semi-Furnished",
  "age_years": 4,
  "floor_number": 5,
  "total_floors": 20,
  "parking": 1,
  "amenities_score": 7.0,
  "facing": "East"
}
```

### 11. `POST /compare`
Accepts 2 to 5 property configurations and returns parallel valuations for side-by-side comparison.

### 12. `POST /affordability`
Calculates loan eligibility, monthly EMI, total interest, and 10-year amortization schedule based on income and loan parameters.

### 13. `POST /simulate`
Simulates sensitivity of valuation when altering parameters (area, BHK, age) on a baseline property.

### 14. `POST /similar-properties`
Returns actual dataset listings matching target city, bedroom count, and area threshold.
