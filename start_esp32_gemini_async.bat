@echo off
echo ================================================================================
echo ESP32-CAM FIRE DETECTION - GEMINI AI (ASYNC OPTIMIZED)
echo ================================================================================
echo.
echo REQUIREMENTS:
echo   - ESP32-CAM with MQTT firmware running
echo   - MQTT Broker: broker.hivemq.com
echo   - Gemini API Key configured
echo   - YOLO model: fire_training/fire_yolov8n_best.pt
echo.
echo FEATURES:
echo   - Auto-discovery ESP32-CAM devices
echo   - Async Gemini verification (non-blocking)
echo   - High sensitivity fire detection
echo   - MQTT control (buzzer, LED, relay)
echo   - Multi-device support
echo.
echo ================================================================================
echo.
echo Starting system in 3 seconds...
timeout /t 3 /nobreak >nul
echo.

python fire_detect_esp32_gemini_async.py

echo.
echo ================================================================================
echo Press any key to exit...
pause >nul
