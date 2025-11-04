@echo off
echo ============================================================
echo 🔥 HYBRID FIRE DETECTION - YOLO + GEMINI 2.0 FLASH
echo ============================================================
echo.
echo ✅ Updated to use Gemini 2.0 Flash REST API
echo ✅ Format sesuai dengan curl documentation
echo ✅ Stable, no SDK dependency issues
echo.
echo 📝 Features:
echo    1. YOLOv8 - Fast detection (primary)
echo    2. Gemini 2.0 Flash - Smart verification
echo    3. REST API - Robust error handling
echo.
echo ⚠️  Requirements:
echo    - Model: fire_yolov8s_ultra_best.pt
echo    - API Key: AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw
echo    - Webcam connected
echo.
echo ============================================================
echo.

cd /d d:\zakaiot

echo 🚀 Starting hybrid fire detection...
echo    Press Ctrl+C to stop if needed
echo.
timeout /t 2

python fire_detect_webcam_gemini_verify.py

pause
