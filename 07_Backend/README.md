# 07 — Backend (FastAPI REST API)

Serves the machine learning inference engine (`Stacking Ensemble`), pan-India analytics, and static frontend SPA.

## Structure
- `app/main.py` — FastAPI entry point + `/static` mount
- `app/core/config.py` — Centralized paths pointing to `01_Dataset`, `05_Model_Development/models`, `06_Model_Evaluation/reports`, and `08_Frontend/public`
- `app/api/` — 16 REST endpoints (`health`, `overview`, `explorer`, `analytics`, `predictions`, `affordability`)
- `app/services/` — `DataService`, `MLService`, `AnalyticsService`
- `scripts/` — `setup.bat`, `start_backend.bat`, `start_backend.ps1`

## Run Locally
```powershell
cd 07_Backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```
