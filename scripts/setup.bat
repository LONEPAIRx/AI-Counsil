@echo off
REM AI Council — Setup Script (Windows)
REM Installs Python dependencies, creates .env from template, checks Ollama

set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%.."

echo ============================================
echo    AI Council — Setup
echo    Project Root: %cd%
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Create virtual environment
echo [1/4] Creating virtual environment...
if not exist "backend\venv" (
    python -m venv backend\venv
    echo    Created backend\venv
) else (
    echo    Virtual environment already exists
)

REM Activate and install deps
echo [2/4] Installing Python dependencies...
call backend\venv\Scripts\activate.bat
pip install -r backend\requirements.txt --quiet

REM Create .env from example if not exists
echo [3/4] Setting up environment variables...
if not exist "backend\.env" (
    copy backend\.env.example backend\.env
    echo    Created backend\.env from template
    echo    [ACTION REQUIRED] Edit backend\.env and add your API keys!
) else (
    echo    backend\.env already exists
)

REM Create directories
echo [4/4] Creating required directories...
if not exist "backend\memory\conversations" mkdir backend\memory\conversations
if not exist "backend\vectordb\chroma_store" mkdir backend\vectordb\chroma_store

echo.
echo ============================================
echo    Setup complete!
echo ============================================
echo.
echo Next steps:
echo   1. Edit backend\.env with your API keys
echo   2. Make sure Ollama is running: ollama serve
echo   3. Run: scripts\start_backend.bat
echo   4. Open frontend\index.html in browser
echo.
pause
