@echo off
REM ============================================
REM FORCE UPDATE ESP32-CAM IP FROM MQTT
REM ============================================
echo.
echo ======================================
echo 📡 ESP32-CAM IP UPDATER
echo ======================================
echo.
echo This will:
echo  1. Connect to MQTT broker
echo  2. Wait for ESP32-CAM IP announcement
echo  3. Update all config files automatically
echo.
echo Make sure:
echo  - ESP32-CAM is powered on
echo  - Connected to RedmiNote13 hotspot
echo  - Serial Monitor shows "MQTT Connected"
echo.
pause

python esp32_ip_manager.py

echo.
echo ======================================
echo Done! Check the output above.
echo ======================================
pause
