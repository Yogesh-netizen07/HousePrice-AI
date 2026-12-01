# 01 — Dataset

Contains the pan-India residential real estate dataset covering all **28 States + 8 Union Territories (36 regions)** and **210 cities**.

## Files
- `Raw_Dataset.csv` — 25,000 raw housing records (18 columns), calibrated against NHB RESIDEX & RBI HPI benchmarks.
- `Processed_Dataset.csv` — 24,999 cleaned records (30 columns) produced by `02_Data_Preprocessing`.
- `metadata/dataset_info.json` — Feature list and distribution metadata.
- `metadata/national_coverage_report.json` — State/city coverage breakdown.
- `generate_dataset.py` — Script used to generate the calibrated dataset.

## Execution Order
Run `02_Data_Preprocessing/Data_Cleaning.ipynb` next to clean `Raw_Dataset.csv` into `Processed_Dataset.csv`.
