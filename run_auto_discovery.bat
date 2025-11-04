@echo off
REM Quick Start with Auto IP Discovery
REM Runs fire detection with automatic ESP32-CAM IP discovery

echo.
echo ================================================
echo   FIRE DETECTION - AUTO IP DISCOVERY
echo ================================================
echo.
echo Starting fire detection with auto IP discovery...
echo.

python firedetect_mqtt.py

if errorlevel 1 (
    echo.
    echo ERROR: Fire detection failed
    pause
)
