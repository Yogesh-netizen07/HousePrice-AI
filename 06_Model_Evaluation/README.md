# 06 — Model Evaluation & Explainability

Evaluates all 8 models on the held-out test set (MAE, RMSE, R², MAPE, Accuracy %, 5-fold CV) and computes SHAP feature importances.

## Files
- `Model_Testing.ipynb` — Google Colab-compatible notebook (Step 5 of the ML workflow).
- `evaluate_models.py` — Generates evaluation JSON and diagnostic plots.
- `shap_explainer.py` — Computes SHAP feature importance values.
- `reports/` — `model_evaluation.json`, `NATIONAL_COVERAGE_REPORT.md`, and `figures/*.png`.
