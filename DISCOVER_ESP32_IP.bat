@echo off
echo ================================================
echo ESP32-CAM IP Auto-Discovery via MQTT
echo ================================================
echo.
echo This will listen to MQTT broadcasts from ESP32-CAM
echo and automatically discover the IP address.
echo.
pause

python discover_esp32_mqtt.py

echo.
pause
