@echo off
REM AI Council — Start ngrok tunnel for demo sharing (Windows)
REM ============================================================
REM FIRST TIME SETUP:
REM   1. Sign up for free at: https://dashboard.ngrok.com/signup
REM   2. Get your auth token from: https://dashboard.ngrok.com/get-started/your-authtoken
REM   3. Run this command once (replace YOUR_TOKEN):
REM      ngrok config add-authtoken YOUR_TOKEN
REM ============================================================

set SCRIPT_DIR=%~dp0
set NGROK_PATH=%LOCALAPPDATA%\Microsoft\WinGet\Packages\Ngrok.Ngrok_Microsoft.Winget.Source_8wekyb3d8bbwe\ngrok.exe

echo ============================================
echo    AI Council — ngrok Remote Sharing
echo ============================================
echo.

REM Check WinGet install path first, then PATH
if exist "%NGROK_PATH%" (
    set NGROK_CMD="%NGROK_PATH%"
    echo [OK] Found ngrok at WinGet location.
) else (
    where ngrok >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] ngrok is not installed.
        echo Install it with: winget install ngrok.ngrok
        echo Then restart this terminal and try again.
        pause
        exit /b 1
    )
    set NGROK_CMD=ngrok
    echo [OK] Found ngrok in PATH.
)

echo.
echo IMPORTANT: Make sure your backend is running first!
echo   (Run scripts\start_backend.bat in another terminal)
echo.
echo Starting tunnel to localhost:8000...
echo The public HTTPS URL will appear below.
echo.
echo To use it:
echo   1. Copy the "Forwarding" HTTPS URL shown below
echo   2. Open AI Council in browser, click the gear icon (Settings)
echo   3. Paste the URL into "Backend URL" and click Save
echo   4. Share the same URL with anyone — they can use YOUR GPU!
echo.
echo Press Ctrl+C to stop the tunnel.
echo ============================================
echo.

%NGROK_CMD% http 8000

pause
