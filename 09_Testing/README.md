# 09 — Testing

Automated `unittest` suite covering datasets, ML artifacts, FastAPI endpoints, and business logic calibration (**44 tests**).

## Test Files
- `test_data.py` — Dataset existence, volume, schema, and cleanliness (6 tests)
- `test_ml.py` — Saved models, performance threshold, inference, feature importance (5 tests)
- `test_backend.py` — End-to-end API & schema validation (13 tests)
- `test_endpoints_direct.py` — Direct handler tests (9 tests)
- `test_sandbox_extended.py` — 36-region coverage, BHK monotonicity, ≥85% accuracy, What-If & affordability (11 tests)
- `run_api_tests.py` — Async `httpx` ASGI runner

## Run All Tests
```powershell
python -m unittest discover -s 09_Testing -p "test_*.py" -v
```
