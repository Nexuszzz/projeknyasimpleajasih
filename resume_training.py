"""
Resume Training dari Checkpoint
=================================
Script ini untuk melanjutkan training yang sempat dihentikan

Usage:
    python resume_training.py

Author: AI Assistant
Date: October 28, 2025
"""

from train_fire_model_custom import FireModelTrainer
from pathlib import Path

def main():
    """Resume training from last checkpoint"""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                   🔄 RESUME FIRE DETECTION TRAINING 🔄                       ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Check for existing checkpoints
    project_dir = Path("fire_training")
    
    if not project_dir.exists():
        print("❌ No training directory found!")
        print("   Please run train_fire_model_custom.py first")
        return
    
    # Find all checkpoints
    checkpoints = list(project_dir.glob('*/weights/last.pt'))
    
    if not checkpoints:
        print("❌ No checkpoint found!")
        print("\n💡 Checkpoints are saved in:")
        print("   fire_training/<run_name>/weights/last.pt")
        print("\nPlease train first with: python train_fire_model_custom.py")
        return
    
    # Show available checkpoints
    print("📂 Available Checkpoints:\n")
    for i, ckpt in enumerate(checkpoints, 1):
        run_name = ckpt.parent.parent.name
        size = ckpt.stat().st_size / 1024 / 1024  # MB
        mtime = ckpt.stat().st_mtime
        
        from datetime import datetime
        time_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"[{i}] {run_name}")
        print(f"    Size: {size:.1f} MB")
        print(f"    Modified: {time_str}")
        print(f"    Path: {ckpt}")
        print()
    
    # Auto-select latest if only one exists
    if len(checkpoints) == 1:
        selected_ckpt = checkpoints[0]
        print(f"✅ Auto-selected: {selected_ckpt.parent.parent.name}\n")
    else:
        # Let user choose
        while True:
            try:
                choice = input(f"Select checkpoint (1-{len(checkpoints)}): ").strip()
                idx = int(choice) - 1
                if 0 <= idx < len(checkpoints):
                    selected_ckpt = checkpoints[idx]
                    break
                else:
                    print(f"Invalid choice. Enter 1-{len(checkpoints)}")
            except ValueError:
                print("Please enter a number")
    
    print("\n" + "="*80)
    print("📊 CHECKPOINT INFO")
    print("="*80)
    print(f"Run: {selected_ckpt.parent.parent.name}")
    print(f"Path: {selected_ckpt}")
    print()
    
    # Ask for continuation
    print("⚠️  Training will continue from this checkpoint")
    print("   Progress will be saved to the same run directory")
    print()
    
    confirm = input("Continue? (y/n): ").strip().lower()
    if confirm != 'y':
        print("❌ Cancelled")
        return
    
    # Configuration
    DATASET_PATH = r"c:\Users\NAUFAL\Downloads\fire detect with lighter.v1i.yolov8"
    MODEL_SIZE = 'n'  # Must match original training
    EPOCHS = 100      # Total epochs (will continue from last)
    IMG_SIZE = 640
    BATCH_SIZE = 16
    
    print("\n" + "="*80)
    print("🔄 RESUMING TRAINING")
    print("="*80)
    
    try:
        # Initialize trainer
        trainer = FireModelTrainer(
            dataset_path=DATASET_PATH,
            model_size=MODEL_SIZE
        )
        
        # Resume training
        results, model_path = trainer.train(
            epochs=EPOCHS,
            imgsz=IMG_SIZE,
            batch_size=BATCH_SIZE,
            patience=50,
            augment=True,
            pretrained=True,
            resume=True,
            resume_from=str(selected_ckpt)
        )
        
        if results is not None:
            print("\n" + "="*80)
            print("✅ TRAINING RESUMED AND COMPLETED!")
            print("="*80)
            print(f"\nModel saved: {model_path}")
            print("\n💡 Next: Test with webcam")
            print("   python fire_detect_webcam_accurate.py")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted!")
        print("You can resume again later with: python resume_training.py")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
