# Machine Learning Methodology & Benchmark Results

## 1. Experimental Setup
All machine learning experiments were conducted using:
- **Framework:** Scikit-Learn 1.9.1 / Python 3.13.7
- **Dataset Partition:** 70% Training (10,498 rows), 15% Validation (2,250 rows), 15% Test (2,250 rows)
- **Validation Scheme:** Stratified 5-Fold Cross-Validation on the training subset
- **Random Seed:** 42 (guaranteeing exact deterministic reproducibility)

---

## 2. Model Performance Leaderboard

| Model Architecture | Test MAE (₹) | Test RMSE (₹) | Test R² Score | 5-Fold CV R² Mean | Training Time (s) | Best Model Selection |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gradient Boosting** | **3,737,347** | **7,096,559** | **0.8180** | **0.8284 ± 0.0174** | **8.0** | **SELECTED ★** |
| Hist Gradient Boosting | 3,538,444 | 7,335,491 | 0.8055 | 0.8347 ± 0.0205 | 1.4 | Alternative |
| Random Forest | 3,571,917 | 7,374,693 | 0.8034 | 0.8210 ± 0.0180 | 3.8 | Evaluated |
| Linear Regression | 4,589,617 | 9,018,335 | 0.7060 | 0.7100 ± 0.0150 | 0.2 | Baseline |
| Decision Tree | 4,556,226 | 10,023,942 | 0.6368 | 0.6450 ± 0.0220 | 0.4 | Evaluated |

---

## 3. Analysis of Learning Behavior
1. **Gradient Boosting vs Random Forest:** Gradient Boosting achieved the lowest Root Mean Squared Error (₹7.09M vs ₹7.37M) by sequentially minimizing gradient residuals, effectively capturing non-linear interactions between geographic location tiers and property built-up area.
2. **Linear Regression Limitations:** While providing high speed (0.2s), OLS underperformed because real-estate prices exhibit multiplicative scaling effects between city tier and square footage rather than purely linear additions.
3. **Cross-Validation Stability:** The tight standard deviation in 5-fold cross-validation ($\pm 0.0174$) confirms that the model generalizes robustly across different regional splits without overfitting.

---

## 4. SHAP Feature Attribution Analysis
Global explainability derived via TreeExplainer on held-out test data reveals:
- **`area_sqft` (43.24%):** Primary determinant; property size drives the base scale of valuation.
- **`city_Mumbai` (20.03%):** Highest positive premium; properties located in Mumbai command significant positive multipliers.
- **`city_Bangalore` (5.59%) & `city_Delhi` (5.05%):** Key metro centers with substantial positive contributions.
- **`state_Maharashtra` & `city_Pune`:** Strong regional valuation drivers.
