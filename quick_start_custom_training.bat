@echo off
REM ================================================================
REM Quick Start - Custom Fire Detection Model Training
REM ================================================================

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║  🔥 FIRE DETECTION - CUSTOM MODEL TRAINING                 ║
echo ║  Dataset: fire detect with lighter.v1i.yolov8             ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

:menu
echo.
echo ══════════════════════════════════════════════════════════════
echo MAIN MENU
echo ══════════════════════════════════════════════════════════════
echo.
echo [1] 📊 Check Dataset
echo [2] 🚀 Train Model (YOLOv8n - Fast)
echo [3] 🎯 Train Model (YOLOv8s - Balanced)
echo [4] 💪 Train Model (YOLOv8m - Accurate)
echo [5] 🧪 Test with Webcam
echo [6] 📖 Open Documentation
echo [7] ❌ Exit
echo.
echo ══════════════════════════════════════════════════════════════
echo.
set /p choice="Select option (1-7): "

if "%choice%"=="1" goto check_dataset
if "%choice%"=="2" goto train_nano
if "%choice%"=="3" goto train_small
if "%choice%"=="4" goto train_medium
if "%choice%"=="5" goto test_webcam
if "%choice%"=="6" goto open_docs
if "%choice%"=="7" goto end

echo Invalid option!
goto menu

:check_dataset
echo.
echo ══════════════════════════════════════════════════════════════
echo CHECKING DATASET
echo ══════════════════════════════════════════════════════════════
echo.
set "DATASET_PATH=c:\Users\NAUFAL\Downloads\fire detect with lighter.v1i.yolov8"

if exist "%DATASET_PATH%\data.yaml" (
    echo ✅ data.yaml found
) else (
    echo ❌ data.yaml NOT FOUND!
    echo    Please download dataset to: %DATASET_PATH%
    goto menu
)

echo.
echo Checking folders...
if exist "%DATASET_PATH%\train\images" (
    dir /b "%DATASET_PATH%\train\images" | find /c /v "" > temp_count.txt
    set /p train_count=<temp_count.txt
    del temp_count.txt
    echo ✅ Train images: %train_count%
) else (
    echo ❌ train/images folder NOT FOUND!
)

if exist "%DATASET_PATH%\valid\images" (
    dir /b "%DATASET_PATH%\valid\images" | find /c /v "" > temp_count.txt
    set /p valid_count=<temp_count.txt
    del temp_count.txt
    echo ✅ Valid images: %valid_count%
) else (
    echo ❌ valid/images folder NOT FOUND!
)

if exist "%DATASET_PATH%\test\images" (
    dir /b "%DATASET_PATH%\test\images" | find /c /v "" > temp_count.txt
    set /p test_count=<temp_count.txt
    del temp_count.txt
    echo ✅ Test images: %test_count%
) else (
    echo ❌ test/images folder NOT FOUND!
)

echo.
echo Dataset Location: %DATASET_PATH%
echo.
pause
goto menu

:train_nano
echo.
echo ══════════════════════════════════════════════════════════════
echo TRAINING YOLOv8n (NANO - FASTEST)
echo ══════════════════════════════════════════════════════════════
echo.
echo Model: YOLOv8n
echo Speed: ⚡⚡⚡⚡⚡ (30+ FPS)
echo Size: ~6 MB
echo Training time: ~20-30 minutes
echo.
echo ⚠️  This will start training. Make sure:
echo    1. Dataset is ready
echo    2. GPU is available (optional, CPU works too)
echo    3. You have time to wait
echo.
set /p confirm="Continue? (y/n): "
if /i not "%confirm%"=="y" goto menu

echo.
echo Starting training...
python train_fire_model_custom.py
echo.
pause
goto menu

:train_small
echo.
echo ══════════════════════════════════════════════════════════════
echo TRAINING YOLOv8s (SMALL - BALANCED)
echo ══════════════════════════════════════════════════════════════
echo.
echo Model: YOLOv8s
echo Speed: ⚡⚡⚡⚡ (20+ FPS)
echo Size: ~22 MB
echo Training time: ~40-60 minutes
echo Accuracy: Better than nano
echo.
set /p confirm="Continue? (y/n): "
if /i not "%confirm%"=="y" goto menu

echo.
echo Starting training...
python train_fire_model_custom.py
REM Note: You need to edit the script to change MODEL_SIZE = 's'
echo.
echo ⚠️  Please edit train_fire_model_custom.py
echo    Change: MODEL_SIZE = 'n'  to  MODEL_SIZE = 's'
echo    Then run the script again
echo.
pause
goto menu

:train_medium
echo.
echo ══════════════════════════════════════════════════════════════
echo TRAINING YOLOv8m (MEDIUM - HIGH ACCURACY)
echo ══════════════════════════════════════════════════════════════
echo.
echo Model: YOLOv8m
echo Speed: ⚡⚡⚡ (15+ FPS)
echo Size: ~52 MB
echo Training time: ~1-2 hours
echo Accuracy: High
echo.
set /p confirm="Continue? (y/n): "
if /i not "%confirm%"=="y" goto menu

echo.
echo Starting training...
REM Note: You need to edit the script to change MODEL_SIZE = 'm'
echo.
echo ⚠️  Please edit train_fire_model_custom.py
echo    Change: MODEL_SIZE = 'n'  to  MODEL_SIZE = 'm'
echo    Then run the script again
echo.
pause
goto menu

:test_webcam
echo.
echo ══════════════════════════════════════════════════════════════
echo TESTING WITH WEBCAM
echo ══════════════════════════════════════════════════════════════
echo.
echo This will start fire detection on your laptop webcam
echo.
echo Features:
echo   ✓ Multi-stage verification
echo   ✓ Color analysis
echo   ✓ Motion detection
echo   ✓ Temporal consistency
echo   ✓ Ultra-accurate
echo.
echo Controls:
echo   q = Quit
echo   r = Toggle recording
echo   s = Screenshot
echo   d = Toggle debug info
echo.
set /p confirm="Start webcam detection? (y/n): "
if /i not "%confirm%"=="y" goto menu

echo.
echo Starting detection...
python fire_detect_webcam_accurate.py
echo.
pause
goto menu

:open_docs
echo.
echo Opening documentation...
start CUSTOM_TRAINING_GUIDE.md
goto menu

:end
echo.
echo ══════════════════════════════════════════════════════════════
echo Thank you for using Fire Detection Training System!
echo ══════════════════════════════════════════════════════════════
echo.
echo 💡 Next steps:
echo    1. Train your model
echo    2. Test with webcam
echo    3. Fine-tune parameters
echo    4. Deploy to production
echo.
pause
exit
