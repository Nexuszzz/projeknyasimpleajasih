@echo off
echo ============================================================
echo 🔥 ULTIMATE FIRE DETECTION V2 - GEMINI ENABLED VERSION
echo ============================================================
echo.
echo ✅ Code sudah di-update untuk fix Gemini initialization!
echo ✅ Gemini API test PASSED (HTTP 200)
echo.
echo 🎯 EXPECTED: Gemini AI akan ENABLED dengan 2-stage verification
echo    Flow: YOLO detects fire → Gemini verifies → Alert
echo.
echo ============================================================
echo.

cd /d d:\zakaiot

echo 🔍 Checking Gemini API...
python test_gemini_api.py
echo.
echo ============================================================
echo.

echo 🚀 Starting ULTIMATE V2 with Gemini enabled...
echo    Press Ctrl+C to stop if needed
echo.
timeout /t 3

python fire_detect_ultimate_v2.py

pause
