@echo off
REM AI Council — Start Backend Server (Windows)

set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%.."

echo Starting AI Council backend from %cd%...
echo.

if not exist "backend\venv" (
    echo [ERROR] Virtual environment not found. Please run scripts\setup.bat first.
    pause
    exit /b 1
)

call backend\venv\Scripts\activate.bat
cd backend
python -m uvicorn main:app --reload --port 8000 --host 0.0.0.0

pause
