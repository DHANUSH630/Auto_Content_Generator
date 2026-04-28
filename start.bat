@echo off
title Auto Content Generator
echo.
echo  ========================================
echo   Auto Content Generator - Starting...
echo  ========================================
echo.

:: Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo  [*] Activating virtual environment...
    call venv\Scripts\activate.bat
)

:: Check dependencies
echo  [*] Checking dependencies...
pip install -r requirements.txt --quiet 2>nul

echo.
echo  [*] Starting server on http://localhost:8000
echo  [*] Press Ctrl+C to stop
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
