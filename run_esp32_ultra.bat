@echo off
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║       🔥 ULTRA-ACCURATE FIRE DETECTION - ESP32-CAM + MQTT 🔥                ║
echo ║                                                                              ║
echo ║  Integration:                                                                ║
echo ║    ✓ Trained YOLOv8s model (90%+ accuracy)                                  ║
echo ║    ✓ ESP32-CAM MJPEG stream                                                 ║
echo ║    ✓ Multi-stage verification (4 stages)                                    ║
echo ║    ✓ MQTT alerts to IoT devices                                             ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.

echo 📋 Pre-flight checks...
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found!
    echo    Install Python 3.8+ first
    pause
    exit /b 1
)
echo ✅ Python OK

REM Check config
if not exist config_esp32_ultra.json (
    echo ⚠️  Config not found, will create default
) else (
    echo ✅ Config found
)

REM Check model
if not exist fire_training\fire_yolov8n_best.pt (
    if not exist models\fire.pt (
        echo ⚠️  Model not found - will try to load from config path
    ) else (
        echo ✅ Model found: models\fire.pt
    )
) else (
    echo ✅ Model found: fire_training\fire_yolov8n_best.pt
)

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo STARTING DETECTION...
echo ═══════════════════════════════════════════════════════════════════════════════
echo.

REM Run detector
python fire_esp32_mqtt_ultra.py

if errorlevel 1 (
    echo.
    echo ❌ Detection failed!
    echo.
    echo 💡 Common issues:
    echo    1. ESP32-CAM not connected - check IP in config_esp32_ultra.json
    echo    2. Model not found - train model first
    echo    3. Dependencies missing - run: pip install -r requirements.txt
    echo.
)

pause
