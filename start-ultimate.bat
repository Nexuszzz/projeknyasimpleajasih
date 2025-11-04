@echo off
echo ================================================================================
echo      ESP32-CAM FIRE DETECTION ULTIMATE - HYBRID SYSTEM
echo ================================================================================
echo.
echo REQUIREMENTS:
echo   1. ESP32-CAM running with HTTP stream (port 81)
echo   2. ESP32 DevKit with MQTT subscriber (buzzer on GPIO 12)
echo   3. Python packages: opencv-python, ultralytics, paho-mqtt
echo.
echo FEATURES:
echo   - Stable 25-35 FPS (HTTP stream)
echo   - Gemini AI verification (90%% accuracy)
echo   - MQTT alerts to ESP32 DevKit (buzzer control)
echo   - Auto-reconnect (unlimited uptime)
echo.
echo ================================================================================
echo.
pause
python fire_detect_esp32_ultimate.py
pause
