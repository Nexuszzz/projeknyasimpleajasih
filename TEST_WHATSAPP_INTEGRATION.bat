@echo off
REM ================================================================================
REM 🧪 TEST WHATSAPP INTEGRATION - COMPREHENSIVE CHECK
REM ================================================================================

setlocal enabledelayedexpansion

echo.
echo ================================================================================
echo            🧪 TESTING WHATSAPP PHOTO INTEGRATION 🧪
echo ================================================================================
echo.

cd /d "%~dp0"

set PASSED=0
set FAILED=0

echo 📋 Running comprehensive system check...
echo.
echo ================================================================================
echo TEST 1: Check Required Files
echo ================================================================================

REM Test 1: Check files
if exist "fire_detect_ultimate.py" (
    echo ✅ fire_detect_ultimate.py EXISTS
    set /a PASSED+=1
) else (
    echo ❌ fire_detect_ultimate.py NOT FOUND
    set /a FAILED+=1
)

if exist "fire_whatsapp_helper.py" (
    echo ✅ fire_whatsapp_helper.py EXISTS
    set /a PASSED+=1
) else (
    echo ❌ fire_whatsapp_helper.py NOT FOUND
    set /a FAILED+=1
)

if exist "config_ultimate.json" (
    echo ✅ config_ultimate.json EXISTS
    set /a PASSED+=1
) else (
    echo ❌ config_ultimate.json NOT FOUND
    set /a FAILED+=1
)

if exist "fire_yolov8s_ultra_best.pt" (
    echo ✅ fire_yolov8s_ultra_best.pt EXISTS
    set /a PASSED+=1
) else (
    echo ⚠️  fire_yolov8s_ultra_best.pt NOT FOUND ^(will use default model^)
)

echo.
echo ================================================================================
echo TEST 2: Check Proxy Server
echo ================================================================================

curl -s http://localhost:8080/health > temp_proxy.json 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✅ Proxy server is RUNNING
    type temp_proxy.json
    set /a PASSED+=1
) else (
    echo ❌ Proxy server NOT REACHABLE
    echo.
    echo To start proxy server:
    echo    cd d:\IotCobwengdev-backup-20251103-203857\proxy-server
    echo    npm start
    set /a FAILED+=1
)
del temp_proxy.json 2>nul

echo.
echo ================================================================================
echo TEST 3: Check WhatsApp Server
echo ================================================================================

curl -s http://localhost:3001/api/whatsapp/status > temp_wa.json 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✅ WhatsApp server is RUNNING
    type temp_wa.json
    set /a PASSED+=1
) else (
    echo ❌ WhatsApp server NOT REACHABLE
    echo.
    echo To start WhatsApp server:
    echo    cd d:\IotCobwengdev-backup-20251103-203857\whatsapp-server
    echo    npm start
    set /a FAILED+=1
)
del temp_wa.json 2>nul

echo.
echo ================================================================================
echo TEST 4: Check WhatsApp Recipients
echo ================================================================================

curl -s http://localhost:3001/api/whatsapp/recipients > temp_recipients.json 2>&1
if %ERRORLEVEL% EQU 0 (
    findstr /C:"phoneNumber" temp_recipients.json > nul
    if !ERRORLEVEL! EQU 0 (
        echo ✅ Recipients CONFIGURED
        type temp_recipients.json
        set /a PASSED+=1
    ) else (
        echo ⚠️  No recipients configured yet
        echo.
        echo To add recipients:
        echo    1. Open http://localhost:5173
        echo    2. Go to WhatsApp Settings
        echo    3. Click Add Recipient
    )
) else (
    echo ❌ Cannot check recipients ^(WhatsApp server offline^)
    set /a FAILED+=1
)
del temp_recipients.json 2>nul

echo.
echo ================================================================================
echo TEST 5: Check ESP32-CAM Configuration
echo ================================================================================

findstr /C:"esp32_cam_url" config_ultimate.json > temp_esp32.txt
if %ERRORLEVEL% EQU 0 (
    echo ✅ ESP32-CAM URL configured:
    type temp_esp32.txt
    set /a PASSED+=1
    
    REM Extract IP from config
    for /f "tokens=2 delims=:" %%a in ('findstr /C:"esp32_cam_url" config_ultimate.json') do (
        set ESP32_URL=%%a
        set ESP32_URL=!ESP32_URL:"=!
        set ESP32_URL=!ESP32_URL:,=!
        set ESP32_URL=!ESP32_URL: =!
    )
    
    echo.
    echo Testing ESP32-CAM connectivity...
    curl -s -m 5 "!ESP32_URL!" > nul 2>&1
    if !ERRORLEVEL! EQU 0 (
        echo ✅ ESP32-CAM is REACHABLE at !ESP32_URL!
        set /a PASSED+=1
    ) else (
        echo ⚠️  ESP32-CAM NOT REACHABLE at !ESP32_URL!
        echo    Check ESP32-CAM power and network
    )
) else (
    echo ❌ ESP32-CAM URL not found in config
    set /a FAILED+=1
)
del temp_esp32.txt 2>nul

echo.
echo ================================================================================
echo TEST 6: Check Python Dependencies
echo ================================================================================

python -c "import cv2; print('✅ OpenCV:', cv2.__version__)" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ OpenCV not installed
    set /a FAILED+=1
) else (
    set /a PASSED+=1
)

python -c "import requests; print('✅ Requests:', requests.__version__)" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Requests not installed
    set /a FAILED+=1
) else (
    set /a PASSED+=1
)

python -c "from ultralytics import YOLO; print('✅ Ultralytics YOLO installed')" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Ultralytics not installed
    set /a FAILED+=1
) else (
    set /a PASSED+=1
)

echo.
echo ================================================================================
echo TEST 7: Verify WhatsApp Integration Code
echo ================================================================================

findstr /C:"send_fire_photo_to_whatsapp" fire_detect_ultimate.py > nul
if %ERRORLEVEL% EQU 0 (
    echo ✅ WhatsApp integration code PRESENT in fire_detect_ultimate.py
    set /a PASSED+=1
) else (
    echo ❌ WhatsApp integration code NOT FOUND
    echo    File might not be updated correctly
    set /a FAILED+=1
)

findstr /C:"whatsapp_enabled" config_ultimate.json > nul
if %ERRORLEVEL% EQU 0 (
    echo ✅ WhatsApp config PRESENT in config_ultimate.json
    set /a PASSED+=1
) else (
    echo ❌ WhatsApp config NOT FOUND in config_ultimate.json
    set /a FAILED+=1
)

echo.
echo ================================================================================
echo TEST SUMMARY
echo ================================================================================
echo.
echo ✅ Passed: %PASSED%
echo ❌ Failed: %FAILED%
echo.

if %FAILED% EQU 0 (
    echo ================================================================================
    echo ✅✅✅ ALL TESTS PASSED! SYSTEM READY! ✅✅✅
    echo ================================================================================
    echo.
    echo You can now start fire detection with:
    echo    START_FIRE_DETECTION_WITH_WHATSAPP.bat
    echo.
    echo Or manually:
    echo    python fire_detect_ultimate.py
    echo.
) else (
    echo ================================================================================
    echo ⚠️⚠️⚠️ SOME TESTS FAILED - FIX REQUIRED ⚠️⚠️⚠️
    echo ================================================================================
    echo.
    echo Please fix the failed tests before running fire detection.
    echo Check the logs above for specific issues.
    echo.
)

echo ================================================================================
echo 📚 For detailed guide, read:
echo    WHATSAPP_PHOTO_INTEGRATION_GUIDE.md
echo ================================================================================
echo.

pause
