@echo off
REM ============================================
REM QUICK START - Fire Detection
REM ============================================
echo.
echo ======================================
echo 🔥 FIRE DETECTION - QUICK START
echo ======================================
echo.

REM Step 1: Check IP from user
echo [Step 1] Check ESP32-CAM IP
echo.
echo Open Arduino IDE Serial Monitor (115200 baud)
echo Look for line: "IP: 10.x.x.x"
echo.
set /p ESP32_IP="Enter ESP32-CAM IP from Serial Monitor: "

if "%ESP32_IP%"=="" (
    echo ❌ No IP entered! Please try again.
    pause
    exit /b 1
)

echo.
echo Using IP: %ESP32_IP%
echo.

REM Step 2: Update configs
echo [Step 2] Updating config files...
echo.

REM Update Python script with IP
echo ESP32_IP = "%ESP32_IP%" > temp_ip.py
type temp_ip.py >> manual_ip_fix.py

REM Create temp Python script to update configs
echo import json > update_configs.py
echo ESP32_IP = "%ESP32_IP%" >> update_configs.py
echo configs = ["config_yolov10.json", "config_esp32_ultra.json", "config_esp32_gemini.json"] >> update_configs.py
echo for config_file in configs: >> update_configs.py
echo     with open(config_file, 'r') as f: >> update_configs.py
echo         config = json.load(f) >> update_configs.py
echo     config['esp32_cam_url'] = f"http://{ESP32_IP}:81/stream" >> update_configs.py
echo     with open(config_file, 'w') as f: >> update_configs.py
echo         json.dump(config, f, indent=4) >> update_configs.py
echo     print(f"✅ Updated: {config_file}") >> update_configs.py

python update_configs.py

echo.
echo ✅ Config files updated!
echo.

REM Step 3: Run fire detection
echo [Step 3] Starting fire detection...
echo.
echo Press Ctrl+C to stop
echo.
timeout /t 3 /nobreak

python firedetect_mqtt.py

del update_configs.py
pause
