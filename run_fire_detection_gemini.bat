@echo off
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║       🔥 FIRE DETECTION WITH GEMINI 2.5 FLASH 🔥                            ║
echo ║                                                                              ║
echo ║  Two-stage detection:                                                        ║
echo ║    1. YOLO - Fast detection (conf ≥ 0.20)                                  ║
echo ║    2. Gemini 2.5 - AI verification (eliminates false positives)            ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.

REM Set API Key
set GOOGLE_API_KEY=AIzaSyD140OV6b-QXGb14T2cZmMM9uowwJ8dZJ8

echo ✅ API Key set!
echo 🚀 Starting hybrid detection...
echo.

REM Run detection
python fire_detect_gemini_v2.py

pause
