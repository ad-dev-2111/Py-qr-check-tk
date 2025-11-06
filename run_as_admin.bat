@echo off
REM Mica QR Studio - Run as Administrator
REM This batch file runs the application with administrator privileges

echo ============================================================
echo   Mica QR Studio - Admin Mode
echo ============================================================
echo.
echo Starting application with administrator privileges...
echo.

REM Run Python with main.py
python main.py

REM Keep window open if there's an error
if errorlevel 1 (
    echo.
    echo Error occurred! Press any key to exit...
    pause >nul
)
