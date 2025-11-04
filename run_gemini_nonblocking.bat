@echo off
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║       🔥 FIRE DETECTION - GEMINI 2.5 FLASH (NON-BLOCKING) 🔥                ║
echo ║                                                                              ║
echo ║  FIXED: Webcam freeze issue                                                  ║
echo ║                                                                              ║
echo ║  Features:                                                                   ║
echo ║    ✓ Background threading for Gemini API                                    ║
echo ║    ✓ Webcam continues running during verification                           ║
echo ║    ✓ UI never freezes                                                       ║
echo ║    ✓ Real-time feedback                                                     ║
echo ║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
echo.

python fire_detect_gemini_nonblocking.py

pause
