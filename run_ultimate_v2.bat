@echo off
REM ============================================
REM ULTIMATE FIRE DETECTION V2 - LAUNCHER
REM ============================================
echo.
echo ======================================
echo 🔥 ULTIMATE FIRE DETECTION V2
echo ======================================
echo.
echo Features:
echo   ✅ 6-Stage Detection Pipeline
echo   ✅ Gemini AI 2.5 Flash Verification
echo   ✅ ESP32-CAM Auto-Discovery
echo   ✅ MQTT IoT Integration
echo   ✅ 95%% Accuracy Target
echo.
echo ======================================
echo.

REM Check ESP32-CAM IP (optional manual update)
set /p UPDATE_IP="Update ESP32-CAM IP? (y/N): "
if /i "%UPDATE_IP%"=="y" (
    echo.
    echo Running IP auto-discovery...
    python manual_ip_fix.py
    echo.
)

REM Start detection
echo Starting Ultimate Fire Detection V2...
echo.
echo ⌨️  Controls:
echo    q = Quit
echo    s = Save screenshot
echo.
timeout /t 2 /nobreak

python fire_detect_ultimate_v2.py

echo.
echo ======================================
echo Detection stopped.
echo ======================================
pause
