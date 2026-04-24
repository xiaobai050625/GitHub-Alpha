@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo [1/3] Installing dependencies...
python -m pip install -q -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo [2/3] Checking config...
if not exist .env (
    echo [ERROR] .env not found
    echo Please copy .env.example to .env and fill in your API keys
    pause
    exit /b 1
)

echo [3/3] Starting analysis...
echo.
cd src
python main.py --force

cd ..
echo.

for /f "tokens=*" %%i in ('dir /b /ad /o-d reports\* 2^>nul') do (
    start "" "reports\%%i"
    goto :done
)
:done

pause
