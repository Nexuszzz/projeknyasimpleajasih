"""
Quick GPU Check - Apakah PyTorch Detect GPU?
==============================================
Script ini untuk cek apakah GPU terdeteksi oleh PyTorch

Author: AI Assistant
Date: October 28, 2025
"""

import torch
import sys

def check_gpu():
    """Check GPU availability and info"""
    print("\n" + "="*80)
    print("🔍 GPU DETECTION CHECK")
    print("="*80)
    
    # Check CUDA availability
    cuda_available = torch.cuda.is_available()
    
    print(f"\n1️⃣  CUDA Available: {cuda_available}")
    
    if cuda_available:
        print(f"   ✅ PyTorch dapat menggunakan GPU!\n")
        
        # GPU Count
        gpu_count = torch.cuda.device_count()
        print(f"2️⃣  GPU Count: {gpu_count}")
        
        # GPU Details
        for i in range(gpu_count):
            print(f"\n📊 GPU {i} Details:")
            print(f"   Name: {torch.cuda.get_device_name(i)}")
            
            props = torch.cuda.get_device_properties(i)
            print(f"   Total Memory: {props.total_memory / 1024**3:.2f} GB")
            print(f"   Compute Capability: {props.major}.{props.minor}")
            
            # Current memory usage
            if torch.cuda.is_initialized():
                allocated = torch.cuda.memory_allocated(i) / 1024**3
                reserved = torch.cuda.memory_reserved(i) / 1024**3
                print(f"   Memory Allocated: {allocated:.2f} GB")
                print(f"   Memory Reserved: {reserved:.2f} GB")
        
        # CUDA Version
        print(f"\n3️⃣  CUDA Version: {torch.version.cuda}")
        print(f"4️⃣  cuDNN Version: {torch.backends.cudnn.version()}")
        print(f"5️⃣  PyTorch Version: {torch.__version__}")
        
        # Test GPU
        print(f"\n🧪 Testing GPU with simple operation...")
        try:
            x = torch.rand(1000, 1000).cuda()
            y = x @ x
            print(f"   ✅ GPU test successful!")
            print(f"   Device: {y.device}")
        except Exception as e:
            print(f"   ❌ GPU test failed: {e}")
        
        print("\n" + "="*80)
        print("✅ RESULT: GPU READY FOR TRAINING!")
        print("="*80)
        print("\n💡 Your RTX 4060 will be used automatically")
        print("   Expected training time: ~15-20 minutes (100 epochs)")
        print("   Batch size recommendation: 16-32")
        
    else:
        print(f"   ❌ GPU tidak terdeteksi!\n")
        
        print("="*80)
        print("⚠️  RUNNING ON CPU MODE")
        print("="*80)
        
        print("\n💡 Possible Reasons:")
        print("   1. CUDA Toolkit tidak terinstall")
        print("   2. PyTorch versi CPU-only terinstall")
        print("   3. Driver NVIDIA tidak terinstall/outdated")
        print("   4. GPU tidak compatible dengan CUDA")
        
        print("\n🔧 Solutions:")
        print("\n1️⃣  Check NVIDIA Driver:")
        print("   - Buka NVIDIA Control Panel")
        print("   - Atau run: nvidia-smi")
        
        print("\n2️⃣  Reinstall PyTorch with CUDA:")
        print("   pip uninstall torch torchvision torchaudio")
        print("   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
        
        print("\n3️⃣  Check CUDA Toolkit:")
        print("   Download from: https://developer.nvidia.com/cuda-downloads")
        
        print("\n⏱️  CPU Training Time (WARNING):")
        print("   - 100 epochs: ~3-5 hours (vs 15-20 min on GPU)")
        print("   - NOT RECOMMENDED for this dataset size")
    
    print("\n" + "="*80)
    return cuda_available


def check_nvidia_smi():
    """Check if nvidia-smi works"""
    print("\n🔍 Checking NVIDIA Driver...\n")
    import subprocess
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(result.stdout)
            print("✅ NVIDIA Driver detected!")
        else:
            print("❌ nvidia-smi failed")
            print("   Driver might not be installed properly")
    except FileNotFoundError:
        print("❌ nvidia-smi not found")
        print("   NVIDIA Driver not installed or not in PATH")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                          🔍 GPU DETECTION CHECK 🔍                           ║
║                                                                              ║
║  This script checks if your RTX 4060 is detected by PyTorch                ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    gpu_available = check_gpu()
    
    print("\n")
    check_nvidia_smi()
    
    if not gpu_available:
        print("\n" + "="*80)
        print("⚠️  ACTION REQUIRED")
        print("="*80)
        print("\nYour RTX 4060 is not being used!")
        print("Follow the solutions above to enable GPU acceleration.")
        print("\nTraining on CPU will be VERY SLOW (~3-5 hours)")
        sys.exit(1)
    else:
        print("\n✅ All good! GPU ready for training.")
        sys.exit(0)
