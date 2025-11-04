@echo off
echo ========================================
echo FIRE DETECTION + WHATSAPP INTEGRATION
echo ========================================
echo.
echo Starting fire detection with WhatsApp notifications...
echo.
echo REQUIREMENTS:
echo 1. Proxy server running (port 8080)
echo 2. WhatsApp server connected (port 3001)
echo 3. Recipients configured in whatsapp-server/recipients.json
echo 4. ESP32-CAM connected to network
echo.
echo ========================================
echo.

cd /d %~dp0

REM Check if fire_whatsapp_helper.py exists
if not exist fire_whatsapp_helper.py (
    echo ERROR: fire_whatsapp_helper.py not found!
    echo Please make sure the file exists in this directory
    pause
    exit /b 1
)

REM Check if fire model exists
if not exist fire_training\fire_yolov8n_best.pt (
    echo WARNING: Fire model not found at fire_training\fire_yolov8n_best.pt
    echo.
    echo Please download the fire detection model first.
    pause
    exit /b 1
)

echo Starting Python fire detection script...
echo.
python fire_detect_esp32_ultimate.py

if errorlevel 1 (
    echo.
    echo ERROR: Python script failed!
    echo.
    echo Common issues:
    echo - Python not installed or not in PATH
    echo - Missing dependencies (run: pip install -r requirements.txt)
    echo - ESP32-CAM not reachable
    echo.
    pause
)
