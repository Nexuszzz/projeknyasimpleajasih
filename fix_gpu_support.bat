@echo off
REM ================================================================
REM Fix GPU Support - Install PyTorch with CUDA
REM ================================================================

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║  🔧 FIX GPU SUPPORT - INSTALL PYTORCH WITH CUDA            ║
echo ║  Target: RTX 4060                                          ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

echo 📊 Current PyTorch Installation:
echo.
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA Available: {torch.cuda.is_available()}'); print(f'CUDA Version: {torch.version.cuda if torch.cuda.is_available() else \"N/A\"}')"

echo.
echo ══════════════════════════════════════════════════════════════
echo.

set /p continue="Do you want to reinstall PyTorch with CUDA support? (y/n): "
if /i not "%continue%"=="y" (
    echo Cancelled.
    pause
    exit /b
)

echo.
echo ══════════════════════════════════════════════════════════════
echo 🔄 REINSTALLING PYTORCH WITH CUDA
echo ══════════════════════════════════════════════════════════════
echo.

echo Step 1: Uninstalling old PyTorch...
pip uninstall -y torch torchvision torchaudio

echo.
echo Step 2: Installing PyTorch with CUDA 12.1...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

echo.
echo Step 3: Verifying installation...
python -c "import torch; print(f'\n✅ PyTorch: {torch.__version__}'); print(f'✅ CUDA Available: {torch.cuda.is_available()}'); print(f'✅ CUDA Version: {torch.version.cuda if torch.cuda.is_available() else \"N/A\"}'); print(f'✅ GPU Name: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"

echo.
echo ══════════════════════════════════════════════════════════════
echo ✅ DONE!
echo ══════════════════════════════════════════════════════════════
echo.
echo 💡 Next steps:
echo    1. Run: python check_gpu.py
echo    2. If GPU detected, start training with GPU!
echo.
pause
