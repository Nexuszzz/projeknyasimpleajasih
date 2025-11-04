@echo off
echo.
echo ============================================================
echo 🔑 SETTING GOOGLE GEMINI API KEY
echo ============================================================
echo.

set GOOGLE_API_KEY=AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw

echo ✅ API Key set for current session: %GOOGLE_API_KEY:~0,20%...
echo.
echo 🚀 Starting fire detection with API key...
echo.

python fire_detect_esp32_ultimate.py

pause
