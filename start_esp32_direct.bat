@echo off
cls
echo ================================================================================
echo ESP32-CAM FIRE DETECTION - DIRECT HTTP STREAM (Simplified)
echo ================================================================================
echo.
echo SIMPLE SETUP:
echo   1. Flash ESP32-CAM dengan firmware HTTP stream
echo   2. Nyalakan ESP32-CAM dan catat IP address dari Serial Monitor
echo   3. Masukkan IP address saat diminta
echo   4. Detection akan otomatis berjalan
echo.
echo REQUIREMENTS:
echo   - ESP32-CAM dengan HTTP stream (port 81)
echo   - Gemini API Key configured
echo   - YOLO model: fire_training/fire_yolov8n_best.pt
echo.
echo FEATURES:
echo   - Direct HTTP stream (no MQTT needed)
echo   - Async Gemini verification
echo   - High sensitivity detection
echo   - Real-time FPS dan statistics
echo.
echo ================================================================================
echo.
echo Starting system...
timeout /t 2 /nobreak >nul
echo.

python fire_detect_esp32_direct.py

echo.
echo ================================================================================
echo Press any key to exit...
pause >nul
