@echo off
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║              📤 PUSH TO GITHUB - GEMINI + IOT PROJECT 📤                     ║
echo ║                                                                              ║
echo ║  Repository: https://github.com/Nexuszzz/geminianiot                        ║
echo ║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Git not found!
    echo    Install Git first: https://git-scm.com/download/win
    pause
    exit /b 1
)
echo ✅ Git installed

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo 📋 PROJECT FILES TO PUSH
echo ═══════════════════════════════════════════════════════════════════════════════
echo.

REM Initialize git if not already
if not exist .git (
    echo 🔧 Initializing git repository...
    git init
    echo ✅ Git initialized
) else (
    echo ✅ Git repository already exists
)

REM Check current remote
git remote -v >nul 2>&1
if errorlevel 1 (
    echo 🔧 Adding GitHub remote...
    git remote add origin https://github.com/Nexuszzz/geminianiot.git
    echo ✅ Remote added
) else (
    echo ✅ Remote already configured
    git remote -v
)

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo 📦 STAGING FILES
echo ═══════════════════════════════════════════════════════════════════════════════
echo.

REM Add Gemini + IoT related files
echo Adding Gemini integration files...
git add fire_detect_gemini_fixed.py
git add fire_detect_gemini_nonblocking.py
git add fire_detect_gemini_v2.py
git add fire_detect_webcam_gemini_verify.py

echo Adding ESP32 + MQTT files...
git add fire_esp32_mqtt_ultra.py
git add firedetect_mqtt.py
git add esp32_devkit_mqtt_subscriber.ino
git add config_esp32_ultra.json

echo Adding fire detection files...
git add fire_detect_webcam_90percent.py
git add fire_detect_webcam_accurate.py
git add fire_detect_final.py
git add fire_detect_robust.py
git add fire_detection.py
git add fire_detection_color.py

echo Adding training files...
git add train_fire_ultra_accurate.py
git add train_fire_model_custom.py
git add train_custom_model.py

echo Adding testing files...
git add test_esp32_connection.py
git add test_mqtt_connection.py
git add compare_detectors.py
git add mqtt_monitor_dashboard.py

echo Adding utilities...
git add check_gpu.py
git add verify_gpu_before_training.py
git add dataset_analyzer.py

echo Adding batch files...
git add run_gemini_2.5_flash.bat
git add run_gemini_nonblocking.bat
git add run_esp32_ultra.bat
git add run_fire_detection_gemini.bat
git add START_90_PERCENT_TRAINING.bat

echo Adding configuration files...
git add config.json
git add config_webcam_accurate.json
git add config_webcam_ultra_s.json
git add requirements.txt
git add requirements_esp32_ultra.txt

echo Adding documentation...
git add README.md
git add README_ESP32_ULTRA_INTEGRATION.md
git add GEMINI_2.5_FLASH_INTEGRATION.md
git add GEMINI_FIX_ERRORS.md
git add FIX_WEBCAM_FREEZE.md
git add QUICK_SETUP_ESP32_ULTRA.md
git add INTEGRATION_COMPLETE_SUMMARY.md
git add INDEX_ESP32_ULTRA_PROJECT.md
git add SETUP_GUIDE.md
git add TROUBLESHOOTING.md
git add IMPORTANT_READ_THIS.md
git add START_HERE.md

echo Adding summaries...
git add GEMINI_FIXED_SUMMARY.txt
git add PROJECT_COMPLETE.txt

echo Adding this push script...
git add push_to_gemini_github.bat

REM Add .gitignore if not exists
if not exist .gitignore (
    echo Creating .gitignore...
    (
        echo # Python
        echo __pycache__/
        echo *.py[cod]
        echo *$py.class
        echo *.so
        echo .Python
        echo env/
        echo venv/
        echo ENV/
        echo.
        echo # YOLO
        echo runs/
        echo *.pt
        echo *.pth
        echo *.weights
        echo.
        echo # Logs
        echo logs/
        echo *.log
        echo.
        echo # Detection outputs
        echo detections/
        echo recordings/
        echo.
        echo # IDE
        echo .vscode/
        echo .idea/
        echo *.code-workspace
        echo.
        echo # OS
        echo .DS_Store
        echo Thumbs.db
        echo desktop.ini
        echo.
        echo # Temp
        echo *.tmp
        echo *.bak
        echo ~*
        echo.
        echo # API Keys ^(commented out - included in code^)
        echo # *.env
        echo.
        echo # Large files
        echo *.avi
        echo *.mp4
        echo *.mov
    ) > .gitignore
    git add .gitignore
    echo ✅ .gitignore created
)

echo.
echo ✅ Files staged

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo 💬 COMMIT MESSAGE
echo ═══════════════════════════════════════════════════════════════════════════════
echo.

set /p COMMIT_MSG="Enter commit message (or press Enter for default): "

if "%COMMIT_MSG%"=="" (
    set COMMIT_MSG=🔥 Gemini AI + IoT Fire Detection System - Complete Integration
)

echo.
echo Commit message: %COMMIT_MSG%
echo.

git commit -m "%COMMIT_MSG%"

if errorlevel 1 (
    echo.
    echo ⚠️  Nothing to commit or commit failed
    echo.
    set /p FORCE_PUSH="Force push anyway? (y/n): "
    if /i not "%FORCE_PUSH%"=="y" (
        echo Cancelled.
        pause
        exit /b 1
    )
)

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo 📤 PUSHING TO GITHUB
echo ═══════════════════════════════════════════════════════════════════════════════
echo.

echo Repository: https://github.com/Nexuszzz/geminianiot
echo Branch: main
echo.

set /p CONFIRM="Push to GitHub? (y/n): "
if /i not "%CONFIRM%"=="y" (
    echo Cancelled.
    pause
    exit /b 0
)

echo.
echo Pushing...

REM Try to push
git push -u origin main

if errorlevel 1 (
    echo.
    echo ⚠️  Push failed. Trying alternative methods...
    echo.
    
    REM Try to pull first (if repo exists remotely)
    echo Attempting to pull first...
    git pull origin main --allow-unrelated-histories
    
    if errorlevel 1 (
        echo.
        echo ⚠️  Pull failed. This might be a new repo.
        echo.
        set /p FORCE="Force push? This will overwrite remote. (y/n): "
        if /i "%FORCE%"=="y" (
            git push -u origin main --force
            if errorlevel 1 (
                echo.
                echo ❌ Force push also failed!
                echo.
                echo 💡 Manual steps:
                echo    1. Go to: https://github.com/Nexuszzz/geminianiot
                echo    2. Make sure repository exists
                echo    3. Check your GitHub credentials
                echo    4. Try: git push -u origin main
                echo.
                pause
                exit /b 1
            )
        ) else (
            echo Push cancelled.
            pause
            exit /b 0
        )
    ) else (
        echo Pull successful, now pushing...
        git push -u origin main
    )
)

echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║                    ✅ SUCCESSFULLY PUSHED TO GITHUB! ✅                      ║
echo ║                                                                              ║
echo ║  Repository: https://github.com/Nexuszzz/geminianiot                        ║
echo ║                                                                              ║
echo ║  What was pushed:                                                            ║
echo ║    • Gemini AI integration files                                             ║
echo ║    • ESP32-CAM + MQTT integration                                            ║
echo ║    • Fire detection scripts (YOLO + Gemini)                                  ║
echo ║    • Non-blocking verification                                               ║
echo ║    • Complete documentation                                                  ║
echo ║    • Testing tools                                                           ║
echo ║    • Configuration files                                                     ║
echo ║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

echo.
echo 🌐 View your repository:
echo    https://github.com/Nexuszzz/geminianiot
echo.
echo 📋 Next steps:
echo    1. Add README.md description on GitHub
echo    2. Configure repository settings
echo    3. Add topics: gemini-ai, yolo, fire-detection, iot, esp32
echo    4. Share your project!
echo.

pause
