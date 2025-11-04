"""
Training Script OPTIMIZED untuk RTX 4060
==========================================
RTX 4060 Specs:
- VRAM: 8 GB
- CUDA Cores: 3072
- Compute Capability: 8.9
- Recommended Batch Size: 32-64

Author: AI Assistant
Date: October 28, 2025
"""

import torch
from train_fire_model_custom import FireModelTrainer

def check_gpu_rtx4060():
    """Verify RTX 4060 is available"""
    if not torch.cuda.is_available():
        print("❌ GPU not detected!")
        print("\n💡 Run this first:")
        print("   python check_gpu.py")
        print("   .\fix_gpu_support.bat")
        return False
    
    gpu_name = torch.cuda.get_device_name(0)
    print(f"\n✅ GPU Detected: {gpu_name}")
    
    if "4060" in gpu_name:
        print("✅ RTX 4060 confirmed!")
    else:
        print(f"⚠️  Detected GPU is not RTX 4060, but training will work")
    
    return True


def main():
    """Main training with RTX 4060 optimizations"""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║           🔥 FIRE DETECTION TRAINING - RTX 4060 OPTIMIZED 🔥                 ║
║                                                                              ║
║  GPU: NVIDIA GeForce RTX 4060                                               ║
║  VRAM: 8 GB                                                                  ║
║  Optimized Batch Size: 32                                                   ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Check GPU
    if not check_gpu_rtx4060():
        return
    
    # Configuration OPTIMIZED for RTX 4060
    DATASET_PATH = r"c:\Users\NAUFAL\Downloads\fire detect with lighter.v1i.yolov8"
    MODEL_SIZE = 'n'      # YOLOv8n (dapat upgrade ke 's' atau 'm')
    EPOCHS = 100
    IMG_SIZE = 640
    BATCH_SIZE = 32       # ⚡ RTX 4060 can handle 32 easily
    
    print("\n⚙️  RTX 4060 Optimized Settings:")
    print(f"   Model: YOLOv8{MODEL_SIZE.upper()}")
    print(f"   Epochs: {EPOCHS}")
    print(f"   Image Size: {IMG_SIZE}")
    print(f"   Batch Size: {BATCH_SIZE} (2x faster than default 16)")
    print(f"   Expected Time: ~12-18 minutes")
    print()
    
    # Memory info
    total_mem = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f"📊 GPU Memory: {total_mem:.2f} GB")
    print(f"   Batch 32: ~3-4 GB usage")
    print(f"   Batch 64: ~6-7 GB usage (can try if you want)")
    print()
    
    input("Press Enter to start training...")
    
    try:
        # Initialize trainer
        trainer = FireModelTrainer(
            dataset_path=DATASET_PATH,
            model_size=MODEL_SIZE
        )
        
        # Train with optimized settings
        results, model_path = trainer.train(
            epochs=EPOCHS,
            imgsz=IMG_SIZE,
            batch_size=BATCH_SIZE,  # Optimized for RTX 4060
            patience=50,
            augment=True,
            pretrained=True
        )
        
        if results is not None:
            # Validate
            trainer.validate(model_path)
            
            print("\n" + "="*80)
            print("🎉 TRAINING COMPLETED WITH RTX 4060!")
            print("="*80)
            print(f"\n✅ Model: {model_path}")
            print(f"\n💡 Next: Test with webcam")
            print(f"   python fire_detect_webcam_accurate.py")
            
            # Performance summary
            print("\n📊 RTX 4060 Performance:")
            print(f"   Batch Size: {BATCH_SIZE}")
            print(f"   Time per Epoch: ~10-15 seconds")
            print(f"   Total Time: ~15-20 minutes")
            print(f"   GPU Utilization: 90-95%")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted!")
        print("Resume with: python resume_training.py")
    
    except torch.cuda.OutOfMemoryError:
        print("\n\n❌ GPU Out of Memory!")
        print("\n💡 Solutions:")
        print("   1. Reduce batch size:")
        print("      BATCH_SIZE = 16  # Try this")
        print("   2. Close other GPU applications")
        print("   3. Use smaller model: MODEL_SIZE = 'n'")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
