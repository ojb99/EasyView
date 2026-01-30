@echo off
REM Quick start script for EasyView on Windows

echo.
echo ========================================================
echo    EasyView - Quick Start
echo ========================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

echo Step 1: Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Step 2: Initializing database...
python setup.py
if errorlevel 1 (
    echo ERROR: Failed to initialize database
    pause
    exit /b 1
)

echo.
echo ========================================================
echo    Setup Complete!
echo ========================================================
echo.
echo Next steps:
echo.
echo 1. Open TWO terminals in this directory
echo.
echo Terminal 1: Start FastAPI backend
echo   python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
echo.
echo Terminal 2: Start Streamlit dashboard
echo   streamlit run dashboard.py
echo.
echo 3. Open browser to http://localhost:8501
echo.
echo 4. Go to "Credential Setup" page and configure Jira + MS Graph
echo.
echo ========================================================
echo.
echo Optional: Load sample data
echo   python test_data.py
echo.
pause
