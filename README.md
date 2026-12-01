# HousePriceAI (PropMetric India) — Analysis and Visualization of House Prices

> **Academic Project:** Analysis and Visualization of House Prices for Understanding Important Factors Affecting Residential Property Values

A complete, modular machine learning and web analytics platform covering **all 28 Indian States and 8 Union Territories (36 regions)** across **210 cities** (25,000 calibrated residential property records), achieving **95.58% prediction accuracy** (`R² = 0.9911`) with a tuned **Stacking Ensemble**.

---

## 📁 Project Structure (Academic Evaluation Layout)

```text
House Price AI/
├── 01_Dataset/                     # Raw & processed datasets, metadata, generator
├── 02_Data_Preprocessing/          # Data_Cleaning.ipynb + data_pipeline.py
├── 03_Exploratory_Data_Analysis/   # EDA.ipynb (pan-India distributions & correlations)
├── 04_Feature_Engineering/         # Feature_Engineering.ipynb (log1p, target encoding, preprocessor)
├── 05_Model_Development/           # Model_Training.ipynb + train_models.py + saved .pkl models
├── 06_Model_Evaluation/            # Model_Testing.ipynb + evaluate_models.py + SHAP + figures
├── 07_Backend/                     # FastAPI REST API + ML/Data/Analytics services
├── 08_Frontend/                    # PropMetric India 12-page SPA (Light & Dark themes)
├── 09_Testing/                     # 44 automated unit & sandbox tests
├── 10_Dashboard/                   # Dashboard launcher & visualization guide
├── 11_Documentation/               # Academic abstract, methodology, Viva Q&A, audit reports
├── requirements.txt                # Python dependencies (Colab & Local)
└── README.md                       # Main project guide
```

---

## ☁️ Running the ML Workflow in Google Colab (Sequential Order)

1. Upload this entire `HousePrice AI` folder to your **Google Drive** (e.g., `MyDrive/HousePrice AI`).
2. Open and run the notebooks in exact sequential order:
   1. `02_Data_Preprocessing/Data_Cleaning.ipynb` $\rightarrow$ Cleans `Raw_Dataset.csv` into `Processed_Dataset.csv`
   2. `03_Exploratory_Data_Analysis/EDA.ipynb` $\rightarrow$ Explores 36 States/UTs, 210 cities, skewness, and correlations
   3. `04_Feature_Engineering/Feature_Engineering.ipynb` $\rightarrow$ Builds 9 engineered features, smoothed target encodings, and `preprocessor.pkl`
   4. `05_Model_Development/Model_Training.ipynb` $\rightarrow$ Trains & tunes 8 models + Stacking Ensemble, saves `.pkl` & JSON metadata to `05_Model_Development/models/`
   5. `06_Model_Evaluation/Model_Testing.ipynb` $\rightarrow$ Evaluates models, generates diagnostic plots, and inspects SHAP feature importance

Every notebook automatically mounts Google Drive and locates `PROJECT_ROOT`.

---

## 💻 Running the Website & Dashboard Locally

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Start Backend & Frontend
```powershell
python 10_Dashboard/dashboard_launcher.py
```
Or run Uvicorn directly:
```powershell
cd 07_Backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Open **`http://localhost:8000`** in your browser.

---

## 🧪 Running Automated Tests

```powershell
python -m unittest discover -s 09_Testing -p "test_*.py" -v
```
Expected output: **`Ran 44 tests — OK`**

---

## 🤖 Model Benchmarks Summary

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

---

> **Academic Note:** The dataset (`01_Dataset/Raw_Dataset.csv`) is synthetically generated and calibrated against NHB RESIDEX and RBI HPI benchmarks for educational demonstration.
