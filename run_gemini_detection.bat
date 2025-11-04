@echo off
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║       🔥 FIRE DETECTION WITH GEMINI AI VERIFICATION 🔥                      ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.

REM Set Gemini API Key
set GEMINI_API_KEY=AIzaSyD140OV6b-QXGb14T2cZmMM9uowwJ8dZJ8

echo ✅ API Key set!
echo 🤖 Starting hybrid detection (YOLO + Gemini AI)...
echo.

REM Run detection
python fire_detect_webcam_gemini_verify.py

pause
