# HousePriceAI — Intelligent Indian Real Estate Analytics & Prediction Platform

> **Academic Project:** Analysis and Visualization of House Prices for Understanding Important Factors Affecting Residential Property Values

A full-stack machine learning platform that analyzes residential property markets across India, discovers factors affecting property prices, visualizes real estate patterns, and predicts property values using ML.

---

## 🏆 Project Status: COMPLETE

| Component | Status |
|-----------|--------|
| Data Pipeline | ✅ 15,000 records, 28 states, 68 cities |
| ML Models | ✅ 5 models; best R²=0.8180 (Gradient Boosting) |
| SHAP Explainability | ✅ TreeExplainer, feature importance |
| Backend API | ✅ 14 FastAPI endpoints |
| Frontend SPA | ✅ 12 pages, dark-mode, responsive |
| Tests | ✅ 33/33 pass |
| Documentation | ✅ 12 academic documents |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+ (tested on Python 3.13.7)
- All dependencies installed (`pip install -r requirements.txt` or run `scripts/setup.bat`)

### 1. Install Dependencies
```powershell
pip install fastapi uvicorn pandas numpy scikit-learn plotly matplotlib seaborn shap scipy joblib openpyxl aiofiles python-multipart
```

### 2. Start the Backend Server
```powershell
cd "c:\Users\PRANAV KARTHIK V\Downloads\HousePrice AI"
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

Or use the startup script:
```
scripts\start_backend.bat
```

### 3. Open in Browser
Navigate to: **http://localhost:8000**

---

## 🧪 Run Tests

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Expected: `Ran 33 tests in ~1.6s — OK`

---

## 📂 Project Structure

```
HousePrice AI/
├── data/
│   ├── raw/india_housing_data.csv          # 15,000 records, 18 columns
│   ├── processed/india_housing_processed.csv
│   └── metadata/dataset_info.json
├── ml/
│   ├── preprocessing/data_pipeline.py
│   ├── training/train_models.py
│   ├── evaluation/evaluate_models.py
│   └── explainability/shap_explainer.py
├── artifacts/
│   ├── models/                             # 5 trained .pkl models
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
│       ├── app.js                          # Page renderers + navigation
│       ├── api.js                          # API client
│       ├── charts.js                       # Plotly.js helpers
│       └── styles.css                      # Dark-mode styles
├── reports/
│   └── figures/                            # 15 evaluation charts
├── docs/                                   # Academic documentation
├── tests/                                  # 33 unit tests
├── scripts/                                # Startup scripts
├── PROJECT_AUDIT.md
├── IMPLEMENTATION_STATUS.md
├── DATASET_COVERAGE.md
├── MODEL_EVALUATION.md
└── TEST_RESULTS.md
```

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Server health check |
| GET | `/api/overview` | Dataset summary statistics |
| GET | `/api/states` | All states with property stats |
| GET | `/api/cities` | All cities with stats |
| GET | `/api/coverage` | National geographic coverage report |
| GET | `/api/analytics` | Full analytics with chart data |
| GET | `/api/models` | All 5 model metrics |
| GET | `/api/best-model` | Best model information |
| GET | `/api/explainability` | SHAP feature importance |
| GET | `/api/heatmap` | State-level price heatmap data |
| GET | `/api/affordability-distribution` | Affordability tier breakdown |
| POST | `/api/predict` | Predict property price |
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

## 🤖 ML Model Performance

| Model | R² Score | MAE | RMSE |
|-------|----------|-----|------|
| Linear Regression | 0.7060 | ₹45.9L | ₹90.2L |
| Decision Tree | 0.6368 | ₹45.6L | ₹100.2L |
| Random Forest | 0.8034 | ₹35.7L | ₹73.7L |
| **Gradient Boosting** ⭐ | **0.8180** | **₹37.4L** | **₹71.0L** |
| Hist Gradient Boosting | 0.8055 | ₹35.4L | ₹73.4L |

**Best Model:** Gradient Boosting (CV R²: 0.8284 ± 0.0174)

**Top SHAP Features:**
1. area_sqft (43.2%) — Property size is the strongest predictor
2. city_Mumbai (20.0%) — Location premium effect
3. city_Delhi, city_Bangalore — Major city premiums
4. bedrooms, amenities_score — Structural quality factors

---

## 📊 Dataset Coverage

- **15,000** property records
- **28** Indian states
- **68** cities (Tier 1, 2, and 3)
- Covers all major metro cities and state capitals

See [`DATASET_COVERAGE.md`](DATASET_COVERAGE.md) for full state-by-state breakdown.

> **Academic Note:** Dataset is algorithmically generated to reflect realistic Indian real estate market proportions. Not sourced from live listings.

---

## 📄 Documentation

| Document | Description |
|----------|-------------|
| [`PROJECT_AUDIT.md`](PROJECT_AUDIT.md) | Full component audit with status |
| [`IMPLEMENTATION_STATUS.md`](IMPLEMENTATION_STATUS.md) | Platform status and startup guide |
| [`DATASET_COVERAGE.md`](DATASET_COVERAGE.md) | State/city coverage report |
| [`MODEL_EVALUATION.md`](MODEL_EVALUATION.md) | ML model comparison and SHAP analysis |
| [`TEST_RESULTS.md`](TEST_RESULTS.md) | Complete test results (33/33 pass) |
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
| ML | Scikit-Learn 1.9.1, SHAP (TreeExplainer) |
| Data | Pandas 2.x, NumPy, Joblib |
| Frontend | Vanilla JavaScript SPA, Plotly.js, Chart.js |
| Styling | Custom CSS, Font Awesome, Google Fonts |
| Testing | Python unittest |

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

*HousePriceAI — Built for academic demonstration of AI/ML in real estate analytics.*
