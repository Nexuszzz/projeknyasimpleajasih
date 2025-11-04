@echo off
REM ESP32-CAM IP Manager
REM Auto-discover ESP32-CAM IP via MQTT

echo.
echo ================================================
echo       ESP32-CAM IP MANAGER
echo ================================================
echo.
echo This tool will:
echo  1. Listen for ESP32-CAM IP via MQTT
echo  2. Auto-update all config files
echo  3. Cache IP for future use
echo.
echo Make sure your ESP32-CAM is:
echo  - Powered ON
echo  - Connected to WiFi
echo  - Running with MQTT enabled
echo.
echo ================================================
echo.
pause

python esp32_ip_manager.py

if errorlevel 1 (
    echo.
    echo ERROR: Failed to run IP manager
    echo Make sure Python and required packages are installed
    echo.
    pause
)
