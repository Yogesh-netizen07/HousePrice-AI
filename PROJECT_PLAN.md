# HousePriceAI — 14-Day Project Plan

> **Course Project** | AI-Powered House Price Prediction for the Indian Real-Estate Market  
> **Stack:** Python · FastAPI · Scikit-learn · SHAP · React · Vite · Tailwind CSS

---

## Project Overview

HousePriceAI is an end-to-end machine-learning web application that predicts residential property prices across Indian cities. Users supply property attributes (location, area, BHK, amenities, etc.) and receive an instant price estimate alongside model-explainability insights powered by SHAP.

---

## Team & Roles

| Role | Responsibility |
|------|---------------|
| ML Engineer | Data pipeline, model training, SHAP explainability |
| Backend Engineer | FastAPI REST API, prediction service, data endpoints |
| Frontend Engineer | React UI, charts (Plotly/Recharts), responsive design |
| DevOps / QA | Environment setup, testing, deployment, documentation |

> *In a solo project, all roles are fulfilled by one person sequentially.*

---

## Milestones at a Glance

```
Day  1-2  │ Project Setup & Data Acquisition
Day  3-4  │ Exploratory Data Analysis (EDA)
Day  5-6  │ Data Preprocessing & Feature Engineering
Day  7-8  │ Model Training, Evaluation & Selection
Day  9-10 │ Model Explainability & Artifact Export
Day 11-12 │ Backend API Development (FastAPI)
Day 13    │ Frontend Development (React)
Day 14    │ Integration, Testing & Final Submission
```

---

## Detailed Day-by-Day Plan

### Phase 1 · Setup & Data (Days 1–2)

#### Day 1 — Environment & Repository Setup

**Goals**
- Establish a reproducible development environment
- Finalise project structure and version control

**Tasks**
- [ ] Create GitHub repository with branch protection on `main`
- [ ] Initialise monorepo structure (`backend/`, `frontend/`, `ml/`, `data/`, `artifacts/`, `reports/`)
- [ ] Write `.gitignore` for Python, Node.js, and data files
- [ ] Create and activate Python virtual environment (`venv`)
- [ ] Install backend dependencies (`requirements.txt`)
- [ ] Bootstrap React + Vite frontend (`pnpm create vite`)
- [ ] Install Tailwind CSS and configure `tailwind.config.js`
- [ ] Write `PROJECT_PLAN.md` (this document)
- [ ] Configure `backend/app/core/config.py` with all path constants

**Deliverables**
- Functional repo with all scaffolding committed
- `requirements.txt` and `package.json` committed

---

#### Day 2 — Data Acquisition & Initial Exploration

**Goals**
- Obtain a representative Indian housing dataset
- Understand raw data shape, types, and quality

**Tasks**
- [ ] Source or generate `india_housing_data.csv` covering ≥10 Indian cities
- [ ] Verify columns: `city`, `locality`, `bhk`, `area_sqft`, `price`, `furnished`, `floor`, `age_years`, `parking`, `lift`, `gym`, `swimming_pool`, `facing`, `property_type`
- [ ] Save raw file to `data/raw/india_housing_data.csv`
- [ ] Run preliminary `df.info()`, `df.describe()`, null-count audit in a notebook
- [ ] Document dataset provenance and licensing in `data/metadata/dataset_info.json`
- [ ] Generate `data/metadata/national_coverage_report.json` with city-wise counts

**Deliverables**
- Raw CSV committed (or symlinked if large)
- `dataset_info.json` and `national_coverage_report.json`

---

### Phase 2 · Exploratory Data Analysis (Days 3–4)

#### Day 3 — Univariate & Bivariate Analysis

**Goals**
- Understand distributions, skewness, and outliers for each feature

**Tasks**
- [ ] Plot price distribution (histogram + KDE); note right skew → log transform candidate
- [ ] Box plots for `price` grouped by `city`, `bhk`, `property_type`, `furnished`
- [ ] Scatter plots: `area_sqft` vs `price`, coloured by `city`
- [ ] Correlation heatmap for numerical features
- [ ] Identify and document outlier thresholds (IQR method)
- [ ] Save all figures to `reports/figures/eda/`

**Deliverables**
- EDA notebook: `reports/eda_analysis.ipynb`
- 8–12 saved figures in `reports/figures/eda/`

---

#### Day 4 — Geospatial & Market Insights

**Goals**
- Surface city-level and locality-level price patterns

**Tasks**
- [ ] Compute median price per city → bar chart (sorted descending)
- [ ] Price per sq-ft heatmap by city
- [ ] Amenity impact analysis (gym, pool, lift) using group means
- [ ] BHK vs median price trend line
- [ ] Age-of-property vs price scatter
- [ ] Write `reports/eda_summary.md` with 10 key findings

**Deliverables**
- Updated EDA notebook with geospatial section
- `reports/eda_summary.md`

---

### Phase 3 · Preprocessing & Feature Engineering (Days 5–6)

#### Day 5 — Cleaning & Encoding

**Goals**
- Produce a clean, model-ready dataset

**Tasks**
- [ ] Handle missing values:
  - Numerical: median imputation
  - Categorical: mode imputation + "Unknown" category
- [ ] Remove/cap outliers (price < 1 L or > 50 Cr, area < 100 or > 10 000 sq-ft)
- [ ] Log-transform `price` and `area_sqft` (store originals for inverse transform)
- [ ] Encode categoricals:
  - `city`, `property_type`, `furnished`, `facing` → One-Hot Encoding
  - `locality` → Target Encoding (mean price per locality)
- [ ] Engineer features: `price_per_sqft`, `total_rooms` (`bhk + 1`), `has_amenities` (binary flag)
- [ ] Save processed CSV to `data/processed/india_housing_processed.csv`

**Deliverables**
- `ml/preprocessing/data_loader.py`
- `ml/preprocessing/feature_engineer.py`
- Processed CSV

---

#### Day 6 — Preprocessing Pipeline

**Goals**
- Encapsulate all transforms in a scikit-learn `Pipeline` for reproducibility

**Tasks**
- [ ] Build `ColumnTransformer` combining `StandardScaler` (numerical) and `OneHotEncoder` (categorical)
- [ ] Split data: 70 % train / 15 % validation / 15 % test (stratified by city)
- [ ] Fit pipeline on train set only; transform val and test
- [ ] Serialise fitted preprocessor to `artifacts/models/preprocessor.pkl`
- [ ] Write unit tests for `data_loader.py` and `feature_engineer.py`

**Deliverables**
- `ml/preprocessing/pipeline.py`
- `artifacts/models/preprocessor.pkl`
- `tests/test_preprocessing.py`

---

### Phase 4 · Model Training & Evaluation (Days 7–8)

#### Day 7 — Baseline & Candidate Models

**Goals**
- Train and compare multiple regression models

**Tasks**
- [ ] Train models:
  1. Linear Regression (baseline)
  2. Ridge / Lasso Regression
  3. Random Forest Regressor
  4. Gradient Boosting (XGBoost or LightGBM)
  5. SVR (optional)
- [ ] Evaluate each on validation set: **RMSE**, **MAE**, **R²**, **MAPE**
- [ ] Log results to `artifacts/model_comparison.json`
- [ ] Plot learning curves for top-2 models

**Deliverables**
- `ml/training/train_models.py`
- `artifacts/model_comparison.json`

---

#### Day 8 — Hyperparameter Tuning & Final Model

**Goals**
- Select and persist the best model

**Tasks**
- [ ] Grid-search / RandomizedSearchCV on the best candidate (Random Forest or GBM)
- [ ] Re-evaluate tuned model on held-out **test set** (one-shot evaluation)
- [ ] Compare test metrics vs validation metrics (check for overfitting)
- [ ] Save best model to `artifacts/models/best_model.pkl`
- [ ] Write `artifacts/best_model.json` with metadata (params, test metrics, feature names)
- [ ] Generate residual plots and actual-vs-predicted scatter

**Deliverables**
- `ml/training/tune_model.py`
- `artifacts/models/best_model.pkl`
- `artifacts/best_model.json`
- `reports/figures/model/` — residual & prediction plots

---

### Phase 5 · Explainability (Days 9–10)

#### Day 9 — SHAP Global Explainability

**Goals**
- Understand which features drive prices globally

**Tasks**
- [ ] Compute SHAP values for the best model on the test set
- [ ] Generate SHAP summary plot (beeswarm)
- [ ] Generate SHAP bar plot (mean |SHAP| feature importance)
- [ ] Save feature-importance ranking to `artifacts/feature_importance.json`
- [ ] Save SHAP plots to `reports/figures/shap/`

**Deliverables**
- `ml/explainability/shap_analysis.py`
- `artifacts/feature_importance.json`
- SHAP figures in `reports/figures/shap/`

---

#### Day 10 — SHAP Local Explainability & Reports

**Goals**
- Enable per-prediction explanations for the API

**Tasks**
- [ ] Implement `explain_prediction(features_dict) → shap_values_dict` function
- [ ] Generate SHAP waterfall plots for 3 sample predictions (low / mid / high)
- [ ] Write `reports/model_report.md` summarising model card, metrics, and top features
- [ ] Export `reports/model_report.html` (auto-generated from markdown)

**Deliverables**
- `ml/explainability/local_explainer.py`
- `reports/model_report.md` / `.html`

---

### Phase 6 · Backend API (Days 11–12)

#### Day 11 — FastAPI Application Skeleton

**Goals**
- Stand up a production-ready FastAPI server

**Tasks**
- [ ] Configure FastAPI app in `backend/app/main.py` with CORS, lifespan, and routers
- [ ] Implement `/health` endpoint returning app version and model status
- [ ] Implement `/api/v1/predict` (POST) accepting property features, returning price + SHAP
- [ ] Implement `/api/v1/properties/stats` (GET) returning city-level market statistics
- [ ] Implement `/api/v1/model/info` (GET) returning model metadata and performance metrics
- [ ] Load models at startup using FastAPI lifespan events (not per-request)
- [ ] Add Pydantic schemas in `backend/app/schemas/` for request/response validation

**Deliverables**
- `backend/app/main.py`
- `backend/app/api/v1/predict.py`
- `backend/app/api/v1/stats.py`
- `backend/app/schemas/prediction.py`

---

#### Day 12 — Services, Error Handling & Testing

**Goals**
- Harden the API with robust error handling and tests

**Tasks**
- [ ] Implement `PredictionService` class in `backend/app/services/prediction_service.py`
- [ ] Implement `DataService` for loading and caching processed data and stats
- [ ] Add structured logging (`logging` module, JSON format)
- [ ] Add input validation error responses (HTTP 422 with field-level messages)
- [ ] Write pytest tests for all API endpoints (`tests/test_api.py`)
- [ ] Test prediction round-trip: inverse log-transform → readable price in INR
- [ ] Document all endpoints with OpenAPI docstrings (auto-served at `/docs`)

**Deliverables**
- `backend/app/services/prediction_service.py`
- `backend/app/services/data_service.py`
- `tests/test_api.py`
- Passing `pytest` run

---

### Phase 7 · Frontend (Day 13)

#### Day 13 — React UI

**Goals**
- Build an intuitive single-page application

**Tasks**
- [ ] Design component hierarchy: `App → Layout → [PredictionForm, ResultCard, FeatureChart, MarketStats]`
- [ ] `PredictionForm`: dropdowns and sliders for all property features; submit calls `/api/v1/predict`
- [ ] `ResultCard`: display predicted price (formatted as ₹ X.XX Cr / L), confidence range
- [ ] `FeatureChart`: horizontal bar chart of SHAP contributions using Recharts or Plotly
- [ ] `MarketStats`: city comparison table / bar chart using data from `/api/v1/properties/stats`
- [ ] Implement loading states, skeleton loaders, and toast error notifications
- [ ] Style with Tailwind CSS; ensure mobile responsiveness
- [ ] Configure Vite proxy (`/api` → `http://localhost:8000`)

**Deliverables**
- `frontend/src/` — all components, hooks, and pages
- `frontend/vite.config.js` with proxy
- Screenshots in `reports/figures/frontend/`

---

### Phase 8 · Integration, Testing & Submission (Day 14)

#### Day 14 — Final Integration & Submission

**Goals**
- Deliver a fully working, documented, and submitted project

**Tasks**
- [ ] End-to-end smoke test: start backend → open frontend → submit prediction → verify SHAP chart
- [ ] Fix any integration bugs found during smoke test
- [ ] Run full test suite (`pytest`) — all tests must pass
- [ ] Write `README.md` with setup instructions, architecture diagram, and screenshots
- [ ] Record a 3–5 minute demo video (optional but recommended)
- [ ] Final `git commit` on `main` with tag `v1.0.0`
- [ ] Submit repository link (and optionally a live deployment URL)

**Deliverables**
- `README.md` — complete project documentation
- Passing test suite
- Tagged `v1.0.0` release on GitHub
- Submission package

---

## Deliverables Checklist

### Code
- [ ] `ml/` — complete data pipeline, training, and explainability modules
- [ ] `backend/` — FastAPI application with all endpoints tested
- [ ] `frontend/` — React SPA with prediction form, result card, and charts

### Data & Artifacts
- [ ] `data/raw/india_housing_data.csv`
- [ ] `data/processed/india_housing_processed.csv`
- [ ] `data/metadata/dataset_info.json`
- [ ] `data/metadata/national_coverage_report.json`
- [ ] `artifacts/models/preprocessor.pkl`
- [ ] `artifacts/models/best_model.pkl`
- [ ] `artifacts/model_comparison.json`
- [ ] `artifacts/best_model.json`
- [ ] `artifacts/feature_importance.json`

### Reports & Documentation
- [ ] `reports/eda_summary.md`
- [ ] `reports/model_report.md`
- [ ] `reports/figures/` — EDA, model, SHAP, and frontend screenshots
- [ ] `README.md`
- [ ] `PROJECT_PLAN.md` (this document)

---

## Technical Stack

| Layer | Technology |
|-------|-----------|
| ML Pipeline | Python 3.11, scikit-learn, XGBoost/LightGBM |
| Explainability | SHAP |
| Backend | FastAPI, Uvicorn, Pydantic v2 |
| Data | Pandas, NumPy, SciPy |
| Visualisation | Plotly, Matplotlib, Seaborn |
| Frontend | React 18, Vite, Tailwind CSS, Recharts |
| Testing | pytest, pytest-asyncio, httpx |
| Version Control | Git, GitHub |

---

## Risk Register

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|-----------|
| Data quality issues (missing cities, inconsistent pricing) | Medium | High | Synthetic augmentation; document limitations |
| Model underfitting on sparse localities | Medium | Medium | Target encoding with smoothing; fall back to city-level mean |
| SHAP computation slow on large datasets | Low | Low | Sample 1 000 rows for background dataset |
| Frontend–backend CORS issues | Low | Medium | Configure CORS in `config.py`; use Vite proxy in dev |
| Deadline overrun | Medium | High | Prioritise core predict endpoint; defer advanced UI features |

---

*Last updated: Day 1*
