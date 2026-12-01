# Research & System Methodology

## 1. Problem Formulation
Property price prediction is formulated as a supervised regression task:
$$\hat{y} = f(\mathbf{x})$$
where $\mathbf{x} \in \mathbb{R}^D$ denotes the feature vector representing physical, configurational, and geographic property attributes, and $y \in \mathbb{R}^+$ denotes the residential listing price in Indian Rupees (INR).

---

## 2. Data Engineering & Preprocessing Workflow

```
[Raw Listings Data: 15,000 Records]
                │
                ▼
      [Duplicate Removal]
                │
                ▼
  [Missing-Value Analysis & Imputation]
    - Numeric: Median Imputation
    - Categorical: Mode / 'Unknown' Imputation
                │
                ▼
   [Physical Outlier Filtration]
    - Area filtering (< 300 sq.ft or > 25,000 sq.ft removed)
    - Bathroom logic validation (bathrooms <= bedrooms + 2)
                │
                ▼
    [Strict Target Leakage Elimination]
    - Excluded 'price_per_sqft' from training input space
                │
                ▼
   [ColumnTransformer Encoding Pipeline]
    - StandardScaler applied to numeric dimensions
    - OneHotEncoder(handle_unknown='ignore') applied to categorical
```

---

## 3. Machine Learning Algorithms Evaluated

### A. Linear Regression (Baseline)
Ordinary Least Squares serves as our interpretable parametric baseline:
$$\min_{\mathbf{w}} \|\mathbf{X}\mathbf{w} - \mathbf{y}\|_2^2$$

### B. Decision Tree Regressor
Non-parametric tree partitioning minimizing variance reduction with restricted `max_depth=10` to avoid memorization.

### C. Random Forest Regressor
Ensemble of 100 decorrelated decision trees using bagging (bootstrap aggregation) and random subspace feature selection:
$$\hat{f}_{rf}(\mathbf{x}) = \frac{1}{B} \sum_{b=1}^B T_b(\mathbf{x})$$

### D. Gradient Boosting Regressor (GBR)
Sequentially fits shallow trees to pseudo-residuals of the squared loss objective:
$$F_m(\mathbf{x}) = F_{m-1}(\mathbf{x}) + \gamma_m h_m(\mathbf{x})$$
Hyperparameters: `n_estimators=100`, `learning_rate=0.1`, `max_depth=3`, `random_state=42`.

### E. HistGradientBoosting Regressor
Histogram-based gradient boosting partitioning continuous values into 256 discrete bins, optimizing training throughput on large datasets.

---

## 4. Evaluation Metrics

1. **Mean Absolute Error (MAE):**
   $$\text{MAE} = \frac{1}{n} \sum_{i=1}^n |y_i - \hat{y}_i|$$
2. **Root Mean Squared Error (RMSE):**
   $$\text{RMSE} = \sqrt{\frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)^2}$$
3. **Coefficient of Determination (R² Score):**
   $$R^2 = 1 - \frac{\sum_{i=1}^n (y_i - \hat{y}_i)^2}{\sum_{i=1}^n (y_i - \bar{y})^2}$$

---

## 5. Model Explainability Framework
To transition beyond "black-box" models, we apply cooperative game theory via **SHAP (SHapley Additive exPlanations)**:
$$\phi_i = \sum_{S \subseteq F \setminus \{i\}} \frac{|S|!(|F| - |S| - 1)!}{|F|!} [f(S \cup \{i\}) - f(S)]$$
TreeExplainer computes exact Shapley values in polynomial time, quantifying positive and negative marginal contributions of each property feature to the final predicted valuation.
