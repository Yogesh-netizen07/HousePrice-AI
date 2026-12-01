# HousePriceAI (PropMetric India) — Intelligent Indian Real Estate Analytics & Prediction Platform

> **Academic Project:** Analysis and Visualization of House Prices for Understanding Important Factors Affecting Residential Property Values

A full-stack machine learning platform that analyzes residential property markets across all 28 Indian States and 8 Union Territories, discovers key factors affecting property prices, visualizes real estate patterns, and predicts property values using an ensemble ML pipeline.

---

## 🏆 Project Status: COMPLETE (v3.0)

| Component | Status |
|-----------|--------|
| Data Pipeline | ✅ 25,000 records (24,999 processed), 36 States & UTs, 210 cities |
| ML Models | ✅ 8 models; best **95.58% Accuracy**, **R² = 0.9911** (Stacking Ensemble) |
| SHAP Explainability | ✅ TreeExplainer, 266 feature importances |
| Backend API | ✅ 16 FastAPI endpoints |
| Frontend SPA | ✅ PropMetric India UI, 12 pages, Light/Dark theme switcher, responsive |
| Tests | ✅ 44/44 pass |
| Documentation | ✅ Academic reports & API documentation |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+ (tested on Python 3.13)
- All dependencies installed (`pip install -r requirements.txt` or manual install below)

### 1. Install Dependencies
```powershell
pip install fastapi uvicorn pandas numpy scikit-learn xgboost lightgbm plotly matplotlib seaborn shap scipy joblib openpyxl aiofiles python-multipart
```

### 2. Start the Backend Server
```powershell
cd "c:\Users\PRANAV KARTHIK V\Downloads\HousePrice AI"
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```

### 3. Open in Browser
Navigate to: **http://localhost:8000**

---

## 🧪 Run Tests

```powershell
cd "c:\Users\PRANAV KARTHIK V\Downloads\HousePrice AI"
python -m unittest discover -s tests -p "test_*.py" -v
```

Expected: `Ran 44 tests in ~2.4s — OK`

---

## 📂 Project Structure

```
HousePrice AI/
├── data/
│   ├── raw/india_housing_data.csv          # 25,000 records, 18 columns
│   ├── processed/india_housing_processed.csv # 24,999 rows, 30 columns
│   └── metadata/
│       ├── dataset_info.json
│       └── national_coverage_report.json
├── ml/
│   ├── preprocessing/data_pipeline.py
│   ├── training/train_models.py            # v3.0 pipeline (log-target, tuning, stacking)
│   ├── evaluation/evaluate_models.py
│   └── explainability/shap_explainer.py
├── artifacts/
│   ├── models/                             # 8 trained .pkl models + best_model.pkl + preprocessor.pkl
│   ├── best_model.json
│   ├── encoding_maps.json
│   ├── feature_importance.json
│   └── model_comparison.json
├── backend/
│   └── app/
│       ├── main.py                         # FastAPI application
│       ├── api/                            # 6 router files
│       ├── services/                       # ML, Data, Analytics services
│       └── schemas/property.py
├── frontend/
│   └── public/
│       ├── index.html                      # 12-page SPA
│       ├── app.js                          # Page renderers + theme toggle + navigation
│       ├── api.js                          # API client
│       ├── charts.js                       # Plotly.js & Chart.js visualizers
│       ├── styles.css                      # PropMetric India Light/Dark design system
│       └── mock_data.json                  # Static snapshot for offline/static preview
├── reports/
│   ├── figures/                            # Evaluation & SHAP charts
│   └── model_evaluation.json
├── docs/                                   # Academic documentation
├── tests/                                  # 44 unit & sandbox tests
├── scripts/                                # Dataset generator & utility scripts
├── PROJECT_AUDIT.md
├── IMPLEMENTATION_STATUS.md
├── DATASET_COVERAGE.md
├── MODEL_EVALUATION.md
├── TEST_REPORT.md
└── TEST_RESULTS.md
```

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Server health check |
| GET | `/api/overview` | Dataset summary statistics |
| GET | `/api/states` | All 36 States & UTs with property stats |
| GET | `/api/cities` | All 210 cities with stats (filterable by state) |
| GET | `/api/coverage` | National geographic coverage report |
| GET | `/api/analytics` | Full analytics with chart data |
| GET | `/api/models` | All 8 model metrics (Accuracy %, R², MAE, RMSE) |
| GET | `/api/best-model` | Best model information |
| GET | `/api/explainability` | SHAP feature importance |
| GET | `/api/heatmap` | State & city price heatmap data |
| GET | `/api/affordability-distribution` | Affordability tier breakdown |
| POST | `/api/predict` | Predict property price with confidence interval |
| POST | `/api/compare` | Compare multiple properties |
| POST | `/api/simulate` | What-if simulation |
| POST | `/api/similar-properties` | Find similar listings |
| POST | `/api/affordability` | EMI and affordability analysis |

### Example: Predict Property Price
```bash
curl -X POST http://localhost:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "state": "Maharashtra",
    "city": "Mumbai",
    "property_type": "Apartment",
    "bedrooms": 2,
    "bathrooms": 2,
    "area_sqft": 850,
    "furnishing": "Semi-Furnished",
    "age_years": 5
  }'
```

---

## 🤖 ML Model Performance (v3.0)

Models are trained on log-transformed target prices (`log1p(price)`), 21 base + engineered features (including smoothed target-encoded city/locality priors and domain interaction ratios), hyperparameter tuning (`RandomizedSearchCV`), and a Ridge-based `StackingRegressor`.

| Model | Accuracy % (100 − MAPE) | R² Score | MAE | RMSE |
|-------|--------------------------|----------|-----|------|
| **Stacking Ensemble** ⭐ | **95.58%** | **0.9911** | **₹5.51L** | **₹12.63L** |
| LightGBM | 95.20% | 0.9894 | ₹5.96L | ₹13.75L |
| Hist Gradient Boosting | 95.14% | 0.9892 | ₹6.20L | ₹13.93L |
| XGBoost | 95.07% | 0.9901 | ₹6.18L | ₹13.34L |
| Gradient Boosting | 93.92% | 0.9849 | ₹7.63L | ₹16.42L |
| Linear Regression | 89.46% | 0.9108 | ₹15.22L | ₹39.97L |
| Decision Tree | 87.45% | 0.9357 | ₹15.73L | ₹33.93L |
| Random Forest | 86.52% | 0.8735 | ₹18.53L | ₹47.59L |

**Best Model:** Stacking Ensemble (`Accuracy = 95.58%`, `R² = 0.9911`; 5-Fold CV R² on XGBoost = `0.9933 ± 0.0003`)

**Top SHAP Features:**
1. `area_sqft` (36.8%) — Property size is the strongest predictor
2. `state_Delhi` (17.4%) — NCR regional valuation premium
3. `city_Mumbai` (7.2%) — Metro city location premium
4. `city_New Delhi` (2.8%) & `city_Bangalore` (2.8%) — Tier-1 urban hubs

---

## 📊 Dataset Coverage

- **25,000** property records (24,999 after cleaning/outlier filtering)
- **36** administrative regions (**28 States + 8 Union Territories**)
- **210** cities across Tier-1, Tier-2, and Tier-3 markets
- Minimum 234+ records even in the smallest Union Territory

See [`DATASET_COVERAGE.md`](DATASET_COVERAGE.md) for the state-by-state breakdown.

> **Academic Note:** The dataset is synthetically generated and calibrated against NHB RESIDEX and RBI HPI benchmarks to reflect realistic Indian real estate proportions. It is not scraped from live listings.

---

## 📄 Documentation

| Document | Description |
|----------|-------------|
| [`PROJECT_AUDIT.md`](PROJECT_AUDIT.md) | Full component audit with status |
| [`IMPLEMENTATION_STATUS.md`](IMPLEMENTATION_STATUS.md) | Platform status and startup guide |
| [`DATASET_COVERAGE.md`](DATASET_COVERAGE.md) | State/city coverage report |
| [`MODEL_EVALUATION.md`](MODEL_EVALUATION.md) | ML model comparison and SHAP analysis |
| [`TEST_RESULTS.md`](TEST_RESULTS.md) | Detailed test results |
| [`TEST_REPORT.md`](TEST_REPORT.md) | Test execution report |
| [`docs/PROJECT_ABSTRACT.md`](docs/PROJECT_ABSTRACT.md) | Academic abstract |
| [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) | Research methodology |
| [`docs/ML_METHODOLOGY.md`](docs/ML_METHODOLOGY.md) | ML pipeline details |
| [`docs/SYSTEM_ARCHITECTURE.md`](docs/SYSTEM_ARCHITECTURE.md) | System design |
| [`docs/VIVA_QA.md`](docs/VIVA_QA.md) | Viva preparation Q&A |
| [`docs/LIMITATIONS.md`](docs/LIMITATIONS.md) | Known limitations |
| [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md) | Full API reference |

---

## 🛠 Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.13, FastAPI, Uvicorn, Pydantic v2 |
| ML | Scikit-Learn 1.9.1, XGBoost, LightGBM, SHAP (TreeExplainer) |
| Data | Pandas, NumPy, Joblib |
| Frontend | Vanilla JavaScript SPA (PropMetric India), Plotly.js, Chart.js |
| Styling | Custom CSS (Light & Dark themes), Font Awesome, Plus Jakarta Sans |
| Testing | Python `unittest` (44 tests) |

---

## 👥 Target Users

- 🏠 **Home Buyers** — Estimate fair property prices
- 💼 **Property Investors** — Identify undervalued markets
- 📚 **Students & Researchers** — Study Indian real estate factors
- 📊 **Property Analysts** — Compare cities and states

---

## ⚠️ Disclaimer

This is an academic project. The dataset and ML models are for educational purposes only and should not be used for actual financial or investment decisions. Property prices in real markets depend on many local factors not captured in this model.

---

*HousePriceAI (PropMetric India) — Built for academic demonstration of AI/ML in real estate analytics.*
