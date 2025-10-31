@echo off
echo ========================================
echo ESP32-CAM Fire Detection System Startup
echo ========================================
echo.
echo This will start:
echo 1. Proxy Server (port 8080)
echo 2. Dashboard Frontend (port 5173)
echo 3. Fire Detection System (optional)
echo.
echo ========================================
echo.

echo [1/2] Starting Proxy Server...
cd proxy-server
start "Proxy Server" cmd /k "npm start"
timeout /t 3 /nobreak >nul

echo.
echo [2/2] Starting Dashboard Frontend...
cd ..
start "Dashboard Frontend" cmd /k "npm run dev"
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo System Started!
echo ========================================
echo.
echo Proxy Server:  http://localhost:8080
echo Dashboard:     http://localhost:5173
echo.
echo To start Fire Detection:
echo   cd D:\zakaiot
echo   python firedetect_mqtt.py
echo.
echo Press any key to exit this window...
pause >nul
