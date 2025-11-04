@echo off
echo ============================================================
echo 🔥 FIRE DETECTION - YOLO + GEMINI 2.0 FLASH (REST API)
echo ============================================================
echo.
echo ✅ Updated to use Gemini 2.0 Flash REST API
echo ✅ Format sesuai curl documentation (no SDK needed)
echo ✅ Robust error handling
echo.
echo 📝 Features:
echo    - YOLOv8 custom model (fire_yolov8n_best.pt)
echo    - Gemini 2.0 Flash verification via REST API
echo    - Webcam detection
echo    - Real-time FPS and accuracy stats
echo.
echo ⚠️  Requirements:
echo    - Model: fire_training/fire_yolov8n_best.pt
echo    - Webcam connected
echo    - Internet connection (for Gemini API)
echo.
echo ============================================================
echo.

cd /d d:\zakaiot

echo 🚀 Starting fire detection...
echo    Press 'q' in window to stop
echo.
timeout /t 2

python fire_detect_gemini_v2.py

pause
