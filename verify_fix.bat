@echo off
REM ============================================
REM VERIFIKASI PERBAIKAN IP HARDCODED
REM ============================================
echo.
echo ======================================
echo 🔍 VERIFICATION - IP HARDCODED FIX
echo ======================================
echo.
echo Checking config files...
echo.

REM Check config files
echo [1] Checking config_yolov10.json...
findstr /C:"esp32_cam_url" config_yolov10.json
echo.

echo [2] Checking config_esp32_ultra.json...
findstr /C:"esp32_cam_url" config_esp32_ultra.json
echo.

echo [3] Checking config_esp32_gemini.json...
findstr /C:"esp32_cam_url" config_esp32_gemini.json
echo.

echo ======================================
echo.
echo Expected values:
echo   "esp32_cam_url": "http://192.168.43.1:81/stream"
echo   (This is placeholder - will be auto-updated)
echo.
echo ======================================
echo.
echo Next steps:
echo   1. Upload esp32_cam_mqtt_broadcast.ino to ESP32-CAM
echo   2. Run: update_ip_first.bat
echo   3. Run: python firedetect_mqtt.py
echo.
echo ======================================
pause
