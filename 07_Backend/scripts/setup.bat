@echo off
echo ===================================================================
echo   HousePriceAI - One-Click Automated Setup and Training Script
echo ===================================================================
echo.
cd /d "%~dp0\.."

echo [1/4] Installing Python dependencies...
pip install fastapi uvicorn pandas numpy scikit-learn plotly matplotlib seaborn shap scipy joblib openpyxl aiofiles python-multipart

echo.
echo [2/4] Generating national housing dataset...
python scripts\generate_dataset.py

echo.
echo [3/4] Running data preprocessing pipeline...
python ml\preprocessing\data_pipeline.py

echo.
echo [4/4] Training and benchmarking machine learning models...
python ml\training\train_models.py
python ml\explainability\shap_explainer.py
python ml\evaluation\evaluate_models.py

echo.
echo ===================================================================
echo   Setup & Model Training Complete!
echo   To launch the platform, run: scripts\start_backend.bat
echo ===================================================================
pause
