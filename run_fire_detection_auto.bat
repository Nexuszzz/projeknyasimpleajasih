@echo off
REM ============================================
REM AUTO-DISCOVER ESP32-CAM IP + RUN DETECTION
REM ============================================
echo.
echo ======================================
echo 🔥 FIRE DETECTION AUTO-START
echo ======================================
echo.

REM Step 1: Auto-discover IP
echo [1/2] Auto-discovering ESP32-CAM IP...
echo.
python esp32_ip_manager.py
echo.

REM Step 2: Run fire detection
echo [2/2] Starting fire detection...
echo.
python firedetect_mqtt.py

pause
