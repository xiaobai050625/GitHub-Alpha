@echo off
chcp 65001 >nul

echo Stopping GitHub Trending analysis...
echo.

tasklist /FI "IMAGENAME eq python.exe" 2>NUL | find /I /N "python.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo Found Python process, terminating...
    taskkill /F /IM python.exe >NUL 2>&1
    echo [Done] All Python processes stopped
) else (
    echo [Info] No running Python process found
)

echo.
pause
