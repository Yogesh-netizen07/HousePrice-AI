# System Architecture & Technical Diagrams

## 1. High-Level Architecture Overview

```mermaid
graph TD
    Client["Web Browser (User Client)"]
    
    subgraph Frontend["Frontend SPA Layer"]
        UI["Modern Vanilla JS SPA (HTML5/CSS3)"]
        Router["Client-Side Hash Router"]
        APIClient["HousePriceAPI Client (Fetch API)"]
        ChartsEngine["Plotly.js & Chart.js Engine"]
    end
    
    subgraph Backend["FastAPI Backend Layer"]
        FastAPIApp["FastAPI Application (ASGI Server)"]
        Routers["Modular Routers (/health, /predict, /analytics, /affordability)"]
        DataSvc["DataService Singleton (Pandas In-Memory Cache)"]
        MLSvc["MLService Singleton (Scikit-Learn Inference)"]
    end
    
    subgraph Storage["Storage & Model Artifacts"]
        RawCSV["data/raw/india_housing_data.csv"]
        ProcCSV["data/processed/india_housing_processed.csv"]
        Models["artifacts/models/*.pkl (GBR, RF, HGB, DT, LR)"]
        Metadata["data/metadata/ & artifacts/*.json"]
    end

    Client <--> UI
    UI --> Router
    Router --> APIClient
    UI --> ChartsEngine
    APIClient <-->|REST HTTP / JSON| FastAPIApp
    FastAPIApp --> Routers
    Routers --> DataSvc
    Routers --> MLSvc
    DataSvc <--> RawCSV
    DataSvc <--> ProcCSV
    MLSvc <--> Models
    MLSvc <--> Metadata
```

---

## 2. Machine Learning Pipeline Architecture

```mermaid
flowchart LR
    A["Raw Dataset (15,000 Records)"] --> B["DataLoader & Validator"]
    B --> C["DataCleaner (Impute & Outliers)"]
    C --> D["Feature Engineering"]
    D --> E["ColumnTransformer Pipeline"]
    
    subgraph Preprocessing["Pipeline Steps"]
        E1["Numeric: SimpleImputer + StandardScaler"]
        E2["Categoric: SimpleImputer + OneHotEncoder"]
    end
    
    E --> E1
    E --> E2
    
    E1 --> F["Model Training Split (70/15/15)"]
    E2 --> F
    
    F --> G1["Linear Regression"]
    F --> G2["Decision Tree"]
    F --> G3["Random Forest"]
    F --> G4["HistGradientBoosting"]
    F --> G5["Gradient Boosting (Best Model)"]
    
    G5 --> H["SHAP TreeExplainer"]
    G5 --> I["Conformal Interval Calibration"]
    G5 --> J["best_model.pkl Artifact"]
```

---

## 3. End-to-End Prediction Request Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend (app.js)
    participant API as FastAPI (/api/predict)
    participant ML as MLService
    participant Model as Gradient Boosting Pipeline
    participant Data as DataService

    User->>Browser: Selects State, City, Area, BHK, Amenities
    Browser->>API: POST /api/predict (JSON payload)
    API->>ML: predict(property_dict)
    ML->>Model: predict(feature_dataframe)
    Model-->>ML: Raw Price Prediction (INR)
    ML->>ML: Calculate Conformal Prediction Interval (±15%)
    ML-->>API: Predicted Price, Interval, Top Features
    API->>Data: Fetch City Benchmark Median Price
    Data-->>API: City Median & Similar Properties
    API-->>Browser: PredictionResponse (JSON)
    Browser->>User: Displays Formatted Valuation, Range, and Market Comparison
```
