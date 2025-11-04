@echo off
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║       🔥 FIRE DETECTION - YOLO + GEMINI 2.5 FLASH 🔥                        ║
echo ║                                                                              ║
echo ║  Two-stage detection:                                                        ║
echo ║    1. YOLO - Fast detection (trained model)                                 ║
echo ║    2. Gemini 2.5 Flash - AI verification (REST API)                         ║
echo ║                                                                              ║
echo ║  Features:                                                                   ║
echo ║    ✓ Base64 image encoding                                                  ║
echo ║    ✓ JSON response parsing                                                  ║
echo ║    ✓ Strict fire verification                                               ║
echo ║    ✓ False positive elimination                                             ║
echo ║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
echo.

echo 📋 Pre-flight checks...
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found!
    pause
    exit /b 1
)
echo ✅ Python OK

REM Check model
if not exist fire_training\fire_yolov8n_best.pt (
    echo ❌ Model not found: fire_training\fire_yolov8n_best.pt
    echo    Train model first or use existing model
    pause
    exit /b 1
)
echo ✅ Model found

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo 🚀 STARTING FIRE DETECTION WITH GEMINI 2.5 FLASH...
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo API Key: AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw
echo Model: gemini-2.5-flash
echo Endpoint: REST API (v1beta)
echo.

REM Run detector
python fire_detect_gemini_fixed.py

if errorlevel 1 (
    echo.
    echo ❌ Detection failed!
    echo.
    echo 💡 Common issues:
    echo    1. Webcam in use - close other programs
    echo    2. Model not found - check path
    echo    3. API error - check internet connection
    echo    4. Dependencies missing - run: pip install requests ultralytics opencv-python
    echo.
)

pause
