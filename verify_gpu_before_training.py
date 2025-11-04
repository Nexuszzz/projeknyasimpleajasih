"""
GPU Verification Script - MUST RUN BEFORE TRAINING
Memastikan GPU terdeteksi dan siap untuk training
"""

import torch
import sys

def verify_gpu():
    """Comprehensive GPU verification"""
    print("\n" + "="*80)
    print("🎮 GPU VERIFICATION FOR FIRE DETECTION TRAINING")
    print("="*80 + "\n")
    
    # Check CUDA availability
    if not torch.cuda.is_available():
        print("❌ CUDA NOT AVAILABLE!")
        print("\n🔍 Possible causes:")
        print("   1. No NVIDIA GPU installed")
        print("   2. CUDA toolkit not installed")
        print("   3. PyTorch installed without CUDA support")
        print("\n💡 Solutions:")
        print("   1. Install CUDA toolkit from NVIDIA")
        print("   2. Reinstall PyTorch with CUDA:")
        print("      pip uninstall torch torchvision")
        print("      pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118")
        print("\n⚠️  Training on CPU will be EXTREMELY SLOW (10-50x slower)!")
        
        response = input("\n❓ Continue with CPU training anyway? (y/n): ")
        if response.lower() != 'y':
            print("\n❌ Training cancelled. Please install CUDA and try again.")
            sys.exit(1)
        return False
    
    # GPU detected
    print("✅ CUDA is available!")
    print(f"✅ PyTorch version: {torch.__version__}")
    print(f"✅ CUDA version: {torch.version.cuda}")
    
    # GPU details
    gpu_count = torch.cuda.device_count()
    print(f"\n🎮 GPU Count: {gpu_count}")
    
    for i in range(gpu_count):
        gpu_name = torch.cuda.get_device_name(i)
        gpu_props = torch.cuda.get_device_properties(i)
        vram_gb = gpu_props.total_memory / 1024**3
        compute_cap = f"{gpu_props.major}.{gpu_props.minor}"
        
        print(f"\n📊 GPU {i}: {gpu_name}")
        print(f"   VRAM: {vram_gb:.2f} GB")
        print(f"   Compute Capability: {compute_cap}")
        print(f"   Multi-Processors: {gpu_props.multi_processor_count}")
        
        # Check if RTX 4060
        if "4060" in gpu_name:
            print("   ✅ RTX 4060 detected - OPTIMAL for training!")
            print("   📈 Recommended settings:")
            print("      - Batch size: 32-40")
            print("      - Model: YOLOv8s")
            print("      - Expected VRAM usage: ~4-5 GB")
        elif "RTX" in gpu_name or "GTX" in gpu_name:
            print(f"   ✅ NVIDIA GPU detected - Good for training!")
            if vram_gb < 6:
                print(f"   ⚠️  Warning: Low VRAM ({vram_gb:.1f} GB)")
                print("      - Recommended batch size: 8-16")
                print("      - Consider using YOLOv8n instead of YOLOv8s")
        else:
            print(f"   ⚠️  Non-NVIDIA gaming GPU detected")
    
    # Memory test
    print(f"\n💾 GPU Memory Status:")
    allocated = torch.cuda.memory_allocated(0) / 1024**3
    cached = torch.cuda.memory_reserved(0) / 1024**3
    total = torch.cuda.get_device_properties(0).total_memory / 1024**3
    free = total - cached
    
    print(f"   Total: {total:.2f} GB")
    print(f"   Free: {free:.2f} GB")
    print(f"   Allocated: {allocated:.2f} GB")
    print(f"   Cached: {cached:.2f} GB")
    
    if free < 4:
        print(f"\n   ⚠️  WARNING: Low free memory ({free:.2f} GB)")
        print("   💡 Recommendations:")
        print("      1. Close other GPU applications")
        print("      2. Reduce batch size")
        print("      3. Use smaller model (YOLOv8n)")
    
    # Simple GPU compute test
    print(f"\n🧪 GPU Compute Test...")
    try:
        x = torch.randn(1000, 1000, device='cuda')
        y = torch.randn(1000, 1000, device='cuda')
        z = torch.matmul(x, y)
        torch.cuda.synchronize()
        print("   ✅ GPU compute test PASSED!")
    except Exception as e:
        print(f"   ❌ GPU compute test FAILED: {e}")
        return False
    
    # Check if cuDNN is available (for faster training)
    if torch.backends.cudnn.enabled:
        print(f"\n✅ cuDNN is enabled (version: {torch.backends.cudnn.version()})")
        print("   This will significantly speed up training!")
    else:
        print(f"\n⚠️  cuDNN is NOT enabled")
        print("   Training will be slower. Consider installing cuDNN.")
    
    # Final recommendation
    print("\n" + "="*80)
    print("📊 TRAINING RECOMMENDATIONS")
    print("="*80)
    
    vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
    
    if vram >= 8:
        print("✅ GPU suitable for ultra-accurate training!")
        print(f"   Recommended config:")
        print(f"   - Model: YOLOv8s (or YOLOv8m for even better accuracy)")
        print(f"   - Batch size: 32-40")
        print(f"   - Expected training time: 45-60 minutes")
    elif vram >= 6:
        print("✅ GPU suitable for accurate training!")
        print(f"   Recommended config:")
        print(f"   - Model: YOLOv8s")
        print(f"   - Batch size: 16-24")
        print(f"   - Expected training time: 60-90 minutes")
    else:
        print("⚠️  Limited VRAM - use conservative settings")
        print(f"   Recommended config:")
        print(f"   - Model: YOLOv8n")
        print(f"   - Batch size: 8-16")
        print(f"   - Expected training time: 90-120 minutes")
    
    print("\n✅ GPU verification complete!")
    print("="*80 + "\n")
    
    return True


def check_ultralytics_gpu():
    """Check if Ultralytics YOLO can use GPU"""
    print("🔍 Checking Ultralytics YOLO GPU support...")
    
    try:
        from ultralytics import YOLO
        import ultralytics
        print(f"✅ Ultralytics version: {ultralytics.__version__}")
        
        # Try to load a model (this will show GPU usage)
        model = YOLO('yolov8n.pt')
        print("✅ YOLO model loaded successfully!")
        
        # Check device
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"✅ YOLO will use device: {device.upper()}")
        
        if device == 'cuda':
            print("✅ Training will use GPU acceleration! 🚀")
        else:
            print("⚠️  Training will use CPU (very slow)")
        
        return True
        
    except ImportError:
        print("❌ Ultralytics not installed!")
        print("\n💡 Install with: pip install ultralytics")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║              🎮 GPU VERIFICATION - FIRE DETECTION TRAINING 🎮                ║
║                                                                              ║
║  This script verifies that your GPU is ready for ultra-accurate training    ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Verify GPU
    gpu_ok = verify_gpu()
    
    # Verify Ultralytics
    print()
    ultralytics_ok = check_ultralytics_gpu()
    
    # Final status
    print("\n" + "="*80)
    print("🎯 FINAL STATUS")
    print("="*80)
    
    if gpu_ok and ultralytics_ok and torch.cuda.is_available():
        print("✅ ALL CHECKS PASSED!")
        print("✅ GPU is ready for training!")
        print("\n🚀 Training will use GPU acceleration (RTX 4060)!")
        print("\n" + "="*80)
        sys.exit(0)
    elif not torch.cuda.is_available():
        print("⚠️  GPU NOT AVAILABLE")
        print("⚠️  Training will be very slow on CPU")
        print("\n💡 Fix GPU issues before training for best results")
        sys.exit(1)
    else:
        print("⚠️  Some checks failed")
        print("⚠️  Training may not work optimally")
        sys.exit(1)
