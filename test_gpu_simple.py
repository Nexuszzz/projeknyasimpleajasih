"""Simple GPU Test"""
import torch

print("\n" + "="*60)
print("GPU VERIFICATION")
print("="*60)

if torch.cuda.is_available():
    print(f"\n✅ GPU DETECTED: {torch.cuda.get_device_name(0)}")
    print(f"✅ VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    print(f"✅ CUDA Version: {torch.version.cuda}")
    print("\n✅ TRAINING WILL USE GPU!")
    print("="*60)
    exit(0)
else:
    print("\n❌ NO GPU DETECTED")
    print("❌ Training will use CPU (SLOW!)")
    print("="*60)
    exit(1)
