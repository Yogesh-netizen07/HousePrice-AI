# 05 — Model Development

Trains, tunes, and ensembles 8 regression algorithms on log-transformed property prices (`log1p(price)`).

## Files
- `Model_Training.ipynb` — Google Colab-compatible notebook (Step 4 of the ML workflow).
- `train_models.py` — Standalone Python training script.
- `predict.py` — Standalone inference utility.
- `models/` — Saved `.pkl` models (`stacking_ensemble.pkl`, `best_model.pkl`, `xgboost.pkl`, `lightgbm.pkl`, etc.) and JSON metadata (`best_model.json`, `model_comparison.json`, `encoding_maps.json`, `feature_importance.json`).

## Best Model
- **Stacking Ensemble** — **95.58% Accuracy**, **R² = 0.9911**, **MAE = ₹5.51L**
