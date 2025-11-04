@echo off
cls
echo ================================================================
echo ESP32-CAM FIRE DETECTION - CONNECTION TEST
echo ================================================================
echo.
echo This will test if the connection fix is working.
echo IP will be tested: 10.185.89.219
echo.
pause

echo.
echo [1/2] Testing fixed connection method...
python test_fixed_connection.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ================================================================
    echo CONNECTION TEST FAILED!
    echo ================================================================
    echo Please check:
    echo   1. ESP32-CAM is powered on
    echo   2. ESP32-CAM is connected to WiFi
    echo   3. IP address is correct: 10.185.89.219
    echo   4. Port 81 is accessible
    echo.
    pause
    exit /b 1
)

echo.
echo [2/2] Ready to start fire detection...
echo.
echo ================================================================
echo CONNECTION TEST PASSED!
echo ================================================================
echo.
echo You can now run the main fire detection system:
echo   python fire_detect_esp32_ultimate.py
echo.
echo Or press any key to start it now...
pause > nul

echo.
echo Starting fire detection system...
python fire_detect_esp32_ultimate.py

pause
