@echo off
REM Stock Analysis Dashboard Launcher for Windows
REM This script sets up and runs the Streamlit application

echo.
echo ========================================
echo    Stock Analysis Dashboard
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo [OK] Python found
echo.

REM Install dependencies
echo [INFO] Installing dependencies...
pip install -q -r requirements.txt

if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo [OK] Dependencies installed
echo.

REM Run the Streamlit app
echo [INFO] Starting Stock Analysis Dashboard...
echo.
echo The app will open in your browser at http://localhost:8501
echo.
echo WARNING: This is an educational tool only - NOT financial advice!
echo.

streamlit run app.py

pause
