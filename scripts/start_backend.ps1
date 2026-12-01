Write-Host "===================================================================" -ForegroundColor Cyan
Write-Host "  Starting HousePriceAI Platform (FastAPI + Modern Web UI)" -ForegroundColor Cyan
Write-Host "===================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Application URL : http://localhost:8000" -ForegroundColor Green
Write-Host "Swagger Docs    : http://localhost:8000/api/docs" -ForegroundColor Green
Write-Host ""

Set-Location "$PSScriptRoot\.."
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
