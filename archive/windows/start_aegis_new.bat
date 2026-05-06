@echo off
echo ========================================
echo    AegisMTD Dual-Mode Cyber Defense
echo    Dashboard Fix Version - 2024
echo ========================================
echo.
echo Starting AegisMTD Platform with dashboard fixes...
echo.

cd /d "%~dp0"

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Create virtual environment if needed
if not exist "backend\venv" (
    echo Creating virtual environment...
    python -m venv backend\venv
)

REM Activate virtual environment
echo Activating virtual environment...
call backend\venv\Scripts\activate.bat

REM Install requirements
echo Installing/updating requirements...
pip install -r backend\requirements.txt >nul 2>&1
pip install requests >nul 2>&1

REM Start the platform with full initialization and dashboard fixes
echo.
echo ========================================
echo   Starting with Dashboard Fixes...
echo   - Database validation
echo   - Data generation
echo   - API endpoint testing
echo   - Dashboard compatibility
echo ========================================
echo.
python start_platform.py

echo.
echo Platform stopped.
pause