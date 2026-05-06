@echo off
echo ========================================
echo    AegisMTD Enterprise Defense Platform
echo ========================================
echo.
echo Starting AegisMTD Platform...
echo.

cd /d "%~dp0\backend"

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Install requirements if needed
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing/updating requirements...
pip install -r requirements.txt

echo.
echo ========================================
echo Starting AegisMTD Platform...
echo ========================================
echo.
echo Dashboard: http://localhost:5000
echo Enterprise UI: http://localhost:5000/enterprise.html
echo.

python app.py

pause