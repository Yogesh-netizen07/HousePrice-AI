@echo off
echo ===================================================================
echo   Starting HousePriceAI Platform (FastAPI + Modern Web UI)
echo ===================================================================
echo.
echo Application will be available at: http://localhost:8000
echo Interactive API Documentation at: http://localhost:8000/api/docs
echo.
cd /d "%~dp0\.."
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
pause
