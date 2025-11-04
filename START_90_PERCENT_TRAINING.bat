@echo off
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║        🔥 FIRE DETECTION - 90%% ACCURACY TRAINING PIPELINE 🔥                 ║
echo ║                                                                              ║
echo ║  This will achieve 90%% accuracy through:                                    ║
echo ║    Step 0: GPU Verification (ENSURES GPU IS USED!)                          ║
echo ║    Step 1: Dataset Analysis                                                 ║
echo ║    Step 2: Ultra-Accurate Training (YOLOv8s, 300 epochs)                   ║
echo ║    Step 3: Webcam Testing                                                   ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
echo ⚠️  REQUIREMENTS:
echo    - RTX 4060 or better GPU
echo    - 8GB+ VRAM
echo    - Python 3.8+
echo    - Ultralytics YOLOv8
echo    - CUDA Toolkit installed
echo.
pause

echo.
echo ══════════════════════════════════════════════════════════════════════════════
echo STEP 0/4: GPU VERIFICATION - ENSURING GPU WILL BE USED!
echo ══════════════════════════════════════════════════════════════════════════════
echo.
echo 🎮 Checking if GPU is detected and ready...
echo.

python verify_gpu_before_training.py

if %errorlevel% neq 0 (
    echo.
    echo ╔══════════════════════════════════════════════════════════════════════════════╗
    echo ║                      ❌ GPU NOT DETECTED! ❌                                  ║
    echo ╚══════════════════════════════════════════════════════════════════════════════╝
    echo.
    echo ⚠️  WARNING: GPU is not available!
    echo.
    echo 💡 SOLUTIONS:
    echo    1. Install CUDA Toolkit from NVIDIA
    echo    2. Reinstall PyTorch with CUDA support:
    echo       pip uninstall torch torchvision
    echo       pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
    echo    3. Update NVIDIA drivers
    echo.
    echo ⏱️  If you continue with CPU:
    echo    - Training will take 3-5 HOURS (vs 45-60 minutes on GPU)
    echo    - NOT RECOMMENDED!
    echo.
    set /p continue="Continue with CPU training anyway? (y/n): "
    if /i not "%continue%"=="y" (
        echo.
        echo ❌ Training cancelled. Please fix GPU issues first.
        echo.
        pause
        exit /b 1
    )
) else (
    echo.
    echo ✅ GPU verification complete!
    echo 🚀 GPU WILL BE USED FOR TRAINING!
    echo.
)

pause

echo.
echo ══════════════════════════════════════════════════════════════════════════════
echo STEP 1/4: DATASET ANALYSIS
echo ══════════════════════════════════════════════════════════════════════════════
echo.
python dataset_analyzer.py
echo.
echo ✅ Dataset analysis complete!
echo.
pause

echo.
echo ══════════════════════════════════════════════════════════════════════════════
echo STEP 2/3: ULTRA-ACCURATE TRAINING (45-60 minutes)
echo ══════════════════════════════════════════════════════════════════════════════
echo.
echo This will train YOLOv8s with:
echo   - 300 epochs
echo   - Heavy augmentation (Mosaic + Mixup + CopyPaste)
echo   - AdamW optimizer
echo   - Cosine learning rate
echo   - Label smoothing
echo.
echo Expected result: mAP@0.5 ≥ 0.85 (85%% minimum for 90%% webcam accuracy)
echo.
pause

python train_fire_ultra_accurate.py

if errorlevel 1 (
    echo.
    echo ❌ Training failed!
    echo Please check error messages above.
    pause
    exit /b 1
)

echo.
echo ✅ Training complete!
echo.
pause

echo.
echo ══════════════════════════════════════════════════════════════════════════════
echo STEP 3/3: WEBCAM TESTING
echo ══════════════════════════════════════════════════════════════════════════════
echo.
echo Testing 90%% accuracy detection with webcam...
echo.
echo Controls:
echo   q = Quit
echo.
echo Watch the accuracy metrics in real-time!
echo.
pause

python fire_detect_webcam_90percent.py

echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                                                                              ║
echo ║                    🎉 ALL STEPS COMPLETED! 🎉                                ║
echo ║                                                                              ║
echo ║  If you achieved 90%% accuracy: CONGRATULATIONS! 🎊                          ║
echo ║                                                                              ║
echo ║  If not yet 90%%:                                                             ║
echo ║    1. Check GUIDE_90_PERCENT_ACCURACY.md for troubleshooting                ║
echo ║    2. Try fine-tuning thresholds                                            ║
echo ║    3. Consider more training epochs (400-500)                               ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
pause
