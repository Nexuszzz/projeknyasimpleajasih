@echo off
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║           🤖 INSTALL GEMINI AI FOR FIRE DETECTION 🤖                        ║
echo ║                                                                              ║
echo ║  This will install Gemini AI SDK to eliminate false positives              ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.

echo 📦 Installing Gemini AI SDK...
echo.

pip install google-generativeai

if errorlevel 1 (
    echo.
    echo ❌ Installation failed!
    pause
    exit /b 1
)

echo.
echo ✅ Gemini AI SDK installed successfully!
echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo NEXT STEPS:
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo 1. Get Gemini API Key (FREE):
echo    → Visit: https://makersuite.google.com/app/apikey
echo    → Login with Google account
echo    → Create API Key
echo    → Copy the key
echo.
echo 2. Set API Key:
echo    → Run this command (replace YOUR_KEY with your actual key):
echo.
echo    $env:GEMINI_API_KEY="YOUR_KEY_HERE"
echo.
echo 3. Run hybrid detection:
echo    → python fire_detect_webcam_gemini_verify.py
echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo.

pause
