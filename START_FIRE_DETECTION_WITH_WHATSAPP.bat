@echo off
REM ================================================================================
REM 🔥 START FIRE DETECTION WITH WHATSAPP PHOTO INTEGRATION
REM ================================================================================
REM 
REM Script ini akan menjalankan fire detection dengan WhatsApp photo sending
REM 
REM Prerequisites:
REM   1. Proxy server sudah running (port 8080)
REM   2. WhatsApp server sudah running dan connected (port 3001)
REM   3. ESP32-CAM sudah streaming
REM   4. Recipients sudah dikonfigurasi
REM
REM ================================================================================

echo.
echo ================================================================================
echo            🔥 FIRE DETECTION + WHATSAPP PHOTO INTEGRATION 🔥
echo ================================================================================
echo.

REM Change to zakaiot directory
cd /d "%~dp0"

REM Check if config exists
if not exist "config_ultimate.json" (
    echo ❌ ERROR: config_ultimate.json not found!
    echo.
    echo Please make sure you are in the correct directory.
    echo Current directory: %CD%
    echo.
    pause
    exit /b 1
)

REM Check if WhatsApp helper exists
if not exist "fire_whatsapp_helper.py" (
    echo ❌ ERROR: fire_whatsapp_helper.py not found!
    echo.
    echo This file is required for WhatsApp integration.
    echo Please copy it from the backup folder.
    echo.
    pause
    exit /b 1
)

REM Check if model exists
if not exist "fire_yolov8s_ultra_best.pt" (
    echo ⚠️  WARNING: fire_yolov8s_ultra_best.pt not found!
    echo.
    echo Model file missing. The script will create default config.
    echo Press any key to continue or Ctrl+C to cancel...
    pause > nul
)

echo ✅ Configuration file found
echo ✅ WhatsApp helper found
echo.

REM Display configuration
echo 📋 Current Configuration:
echo.
type config_ultimate.json | findstr /C:"esp32_cam_url" /C:"whatsapp_enabled" /C:"proxy_server_url"
echo.

echo ================================================================================
echo 🚀 STARTING FIRE DETECTION...
echo ================================================================================
echo.
echo 💡 Tips:
echo    - Press 'q' to quit
echo    - When fire detected, photo will auto-send to WhatsApp
echo    - Check WhatsApp server logs for delivery status
echo    - Cooldown: 60 seconds between photos
echo.
echo ================================================================================
echo.

REM Check if proxy server is running
echo 🔍 Checking proxy server...
curl -s http://localhost:8080/health > nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ WARNING: Proxy server not reachable at http://localhost:8080
    echo.
    echo Please start proxy server first:
    echo    1. Open terminal
    echo    2. cd d:\IotCobwengdev-backup-20251103-203857\proxy-server
    echo    3. npm start
    echo.
    echo Press any key to continue anyway or Ctrl+C to cancel...
    pause > nul
) else (
    echo ✅ Proxy server is running
)

REM Check if WhatsApp server is running
echo 🔍 Checking WhatsApp server...
curl -s http://localhost:3001/api/whatsapp/status > nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ WARNING: WhatsApp server not reachable at http://localhost:3001
    echo.
    echo Please start WhatsApp server first:
    echo    1. Open terminal
    echo    2. cd d:\IotCobwengdev-backup-20251103-203857\whatsapp-server
    echo    3. npm start
    echo.
    echo Press any key to continue anyway or Ctrl+C to cancel...
    pause > nul
) else (
    echo ✅ WhatsApp server is running
)

echo.
echo ================================================================================
echo 🔥 LAUNCHING FIRE DETECTION SYSTEM...
echo ================================================================================
echo.

REM Run Python script
python fire_detect_ultimate.py

REM If script exits
echo.
echo.
echo ================================================================================
echo 🛑 FIRE DETECTION STOPPED
echo ================================================================================
echo.
echo Thank you for using Fire Detection System!
echo.
pause
