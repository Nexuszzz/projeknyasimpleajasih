@echo off
echo ========================================
echo PUSH ULTIMATE FIRE DETECTION TO GITHUB
echo ========================================
echo.
echo Repository: https://github.com/Nexuszzz/geminianiot
echo.

cd /d D:\zakaiot

echo Step 1: Add files...
git add fire_detect_ultimate.py
git add fire_detect_esp32_gemini.py
git add config_ultimate.json
git add config_esp32_gemini.json
git add run_ultimate.bat
git add run_esp32_gemini.bat
git add test_esp32_ultimate.py
git add ULTIMATE_INTEGRATION_GUIDE.md
git add SETUP_ESP32_CAM_QUICK.md
git add GEMINI_FIX_RESPONSE.md

echo.
echo Step 2: Commit...
git commit -m "Add ultimate fire detection integration with ESP32-CAM and Gemini 2.5 Flash"

echo.
echo Step 3: Push to GitHub...
git push origin main

echo.
echo ========================================
echo DONE!
echo ========================================
pause
