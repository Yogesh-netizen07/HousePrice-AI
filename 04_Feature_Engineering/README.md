# 04 — Feature Engineering

Applies domain feature engineering (`log_area`, `bed_bath_ratio`, `area_per_bed`, `floor_ratio`, `age_bucket`, `is_new`, `tier_area_interact`), empirical-Bayes smoothed target encoding (`locality_price_enc`, `city_price_enc`), and builds the `ColumnTransformer` preprocessor.

## Files
- `Feature_Engineering.ipynb` — Google Colab-compatible notebook (Step 3 of the ML workflow).

## Outputs
Saves `encoding_maps.json` and `preprocessor.pkl` into `05_Model_Development/models/`.
