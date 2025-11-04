"""
Training Script untuk Fire Detection Model - CUSTOM DATASET
=================================================================
Dataset: fire detect with lighter.v1i.yolov8
Classes: Ates (Turkish for fire), fire
Total: 455 train + 190 valid + 114 test images

Training Features:
- YOLOv8n/s/m/l/x support
- Data augmentation
- Transfer learning
- Performance monitoring
- Best model auto-save
- Training visualization

Author: AI Assistant
Date: October 28, 2025
"""

import os
import yaml
import shutil
from pathlib import Path
from datetime import datetime
from ultralytics import YOLO
import torch

class FireModelTrainer:
    def __init__(self, dataset_path, model_size='n'):
        """
        Initialize trainer
        
        Args:
            dataset_path: Path to dataset root (where data.yaml is)
            model_size: 'n'=nano, 's'=small, 'm'=medium, 'l'=large, 'x'=xlarge
        """
        print("\n" + "="*80)
        print("🔥 FIRE DETECTION MODEL TRAINING")
        print("="*80)
        
        self.dataset_path = Path(dataset_path)
        self.model_size = model_size
        self.project_dir = Path("fire_training")
        self.project_dir.mkdir(exist_ok=True)
        
        # Verify dataset
        self.data_yaml = self.dataset_path / "data.yaml"
        if not self.data_yaml.exists():
            raise FileNotFoundError(f"data.yaml not found at {self.data_yaml}")
        
        print(f"📁 Dataset: {self.dataset_path}")
        print(f"📊 Config: {self.data_yaml}")
        
        # Load and fix data.yaml
        self.prepare_data_yaml()
        
        # Select model
        self.model_path = f"yolov8{model_size}.pt"
        print(f"🤖 Model: YOLOv8{model_size.upper()}")
        
        # System info
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"💻 Device: {self.device.upper()}")
        if self.device == 'cuda':
            print(f"   GPU: {torch.cuda.get_device_name(0)}")
            print(f"   Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        print("="*80 + "\n")
    
    def prepare_data_yaml(self):
        """Prepare and fix data.yaml"""
        with open(self.data_yaml, 'r') as f:
            data = yaml.safe_load(f)
        
        # Fix paths to absolute
        dataset_root = self.dataset_path.absolute()
        data['train'] = str(dataset_root / 'train' / 'images')
        data['val'] = str(dataset_root / 'valid' / 'images')
        data['test'] = str(dataset_root / 'test' / 'images')
        
        # Save fixed yaml
        self.fixed_yaml = self.project_dir / "data_fixed.yaml"
        with open(self.fixed_yaml, 'w') as f:
            yaml.dump(data, f, default_flow_style=False)
        
        print(f"✅ Data config prepared:")
        print(f"   Classes: {data['nc']} ({', '.join(data['names'])})")
        print(f"   Train: {data['train']}")
        print(f"   Valid: {data['val']}")
        
        # Check if images exist
        train_images = list(Path(data['train']).glob('*'))
        valid_images = list(Path(data['val']).glob('*'))
        
        if len(train_images) == 0:
            print(f"\n⚠️  WARNING: No images found in train/images!")
            print(f"   Please check if images are in the correct location.")
            print(f"   Expected: {data['train']}")
        else:
            print(f"   Train images: {len(train_images)}")
            print(f"   Valid images: {len(valid_images)}")
    
    def train(self, 
              epochs=100,
              imgsz=640,
              batch_size=16,
              patience=50,
              augment=True,
              pretrained=True,
              resume=False,
              resume_from=None):
        """
        Train model
        
        Args:
            epochs: Number of training epochs (default: 100)
            imgsz: Image size (default: 640)
            batch_size: Batch size (default: 16, reduce if OOM)
            patience: Early stopping patience (default: 50)
            augment: Enable data augmentation (default: True)
            pretrained: Use pretrained weights (default: True)
            resume: Resume from last checkpoint (default: False)
            resume_from: Path to checkpoint file (optional, auto-detect if None)
        """
        print("\n" + "="*80)
        print("🚀 STARTING TRAINING" + (" - RESUME MODE" if resume else ""))
        print("="*80)
        print(f"⚙️  Configuration:")
        print(f"   Epochs: {epochs}")
        print(f"   Image size: {imgsz}")
        print(f"   Batch size: {batch_size}")
        print(f"   Patience: {patience}")
        print(f"   Augmentation: {augment}")
        print(f"   Pretrained: {pretrained}")
        print(f"   Resume: {resume}")
        print("="*80 + "\n")
        
        # Handle resume
        if resume:
            if resume_from and Path(resume_from).exists():
                print(f"📂 Resuming from: {resume_from}")
                model = YOLO(resume_from)
            else:
                # Auto-detect last checkpoint
                checkpoints = list(self.project_dir.glob('*/weights/last.pt'))
                if checkpoints:
                    latest = max(checkpoints, key=lambda p: p.stat().st_mtime)
                    print(f"📂 Auto-detected checkpoint: {latest}")
                    model = YOLO(str(latest))
                else:
                    print("⚠️  No checkpoint found, starting fresh training")
                    model = YOLO(self.model_path)
        else:
            # Load model
            model = YOLO(self.model_path)
        
        # Training arguments
        train_args = {
            'data': str(self.fixed_yaml),
            'epochs': epochs,
            'imgsz': imgsz,
            'batch': batch_size,
            'patience': patience,
            'save': True,
            'device': self.device,
            'workers': 4,
            'project': str(self.project_dir),
            'name': f'fire_yolov8{self.model_size}_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            'exist_ok': True,
            'pretrained': pretrained,
            'optimizer': 'SGD',
            'verbose': True,
            'seed': 42,
            'deterministic': True,
            'single_cls': False,
            'rect': False,
            'cos_lr': True,
            'close_mosaic': 10,
            'resume': resume,
            'amp': True,  # Automatic Mixed Precision
            'fraction': 1.0,
            'profile': False,
            'freeze': None,
            'lr0': 0.01,
            'lrf': 0.01,
            'momentum': 0.937,
            'weight_decay': 0.0005,
            'warmup_epochs': 3.0,
            'warmup_momentum': 0.8,
            'warmup_bias_lr': 0.1,
            'box': 7.5,
            'cls': 0.5,
            'dfl': 1.5,
            'pose': 12.0,
            'kobj': 1.0,
            'label_smoothing': 0.0,
            'nbs': 64,
            'hsv_h': 0.015,
            'hsv_s': 0.7,
            'hsv_v': 0.4,
            'degrees': 0.0,
            'translate': 0.1,
            'scale': 0.5,
            'shear': 0.0,
            'perspective': 0.0,
            'flipud': 0.0,
            'fliplr': 0.5,
            'mosaic': 1.0,
            'mixup': 0.0,
            'copy_paste': 0.0,
        }
        
        # Disable augmentation if requested
        if not augment:
            train_args.update({
                'hsv_h': 0.0,
                'hsv_s': 0.0,
                'hsv_v': 0.0,
                'degrees': 0.0,
                'translate': 0.0,
                'scale': 0.0,
                'shear': 0.0,
                'perspective': 0.0,
                'flipud': 0.0,
                'fliplr': 0.0,
                'mosaic': 0.0,
                'mixup': 0.0,
            })
        
        try:
            # Start training
            results = model.train(**train_args)
            
            print("\n" + "="*80)
            print("✅ TRAINING COMPLETED!")
            print("="*80)
            
            # Save best model
            best_model = Path(results.save_dir) / "weights" / "best.pt"
            final_model = self.project_dir / f"fire_yolov8{self.model_size}_best.pt"
            
            if best_model.exists():
                shutil.copy(best_model, final_model)
                print(f"💾 Best model saved: {final_model}")
                print(f"📊 Training results: {results.save_dir}")
            
            return results, final_model
            
        except Exception as e:
            print(f"\n❌ Training failed: {e}")
            import traceback
            traceback.print_exc()
            return None, None
    
    def validate(self, model_path=None):
        """Validate trained model"""
        if model_path is None:
            model_path = self.project_dir / f"fire_yolov8{self.model_size}_best.pt"
        
        if not Path(model_path).exists():
            print(f"❌ Model not found: {model_path}")
            return None
        
        print("\n" + "="*80)
        print("🔍 VALIDATING MODEL")
        print("="*80)
        
        model = YOLO(str(model_path))
        results = model.val(data=str(self.fixed_yaml))
        
        print("\n📊 Validation Results:")
        print(f"   mAP50: {results.results_dict.get('metrics/mAP50(B)', 0):.4f}")
        print(f"   mAP50-95: {results.results_dict.get('metrics/mAP50-95(B)', 0):.4f}")
        print(f"   Precision: {results.results_dict.get('metrics/precision(B)', 0):.4f}")
        print(f"   Recall: {results.results_dict.get('metrics/recall(B)', 0):.4f}")
        
        return results
    
    def export(self, model_path=None, formats=['onnx', 'torchscript']):
        """Export model to different formats"""
        if model_path is None:
            model_path = self.project_dir / f"fire_yolov8{self.model_size}_best.pt"
        
        if not Path(model_path).exists():
            print(f"❌ Model not found: {model_path}")
            return
        
        print("\n" + "="*80)
        print("📦 EXPORTING MODEL")
        print("="*80)
        
        model = YOLO(str(model_path))
        
        for fmt in formats:
            try:
                print(f"\nExporting to {fmt.upper()}...")
                model.export(format=fmt)
                print(f"✅ {fmt.upper()} export successful")
            except Exception as e:
                print(f"❌ {fmt.upper()} export failed: {e}")


def main():
    """Main training pipeline"""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                   🔥 FIRE DETECTION MODEL TRAINING 🔥                        ║
║                                                                              ║
║  Dataset: fire detect with lighter.v1i.yolov8                               ║
║  Classes: Ates (Turkish fire), fire                                         ║
║  Total: 759 images (455 train + 190 valid + 114 test)                      ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Configuration
    DATASET_PATH = r"c:\Users\NAUFAL\Downloads\fire detect with lighter.v1i.yolov8"
    MODEL_SIZE = 'n'  # Options: 'n', 's', 'm', 'l', 'x'
    EPOCHS = 100
    IMG_SIZE = 640
    BATCH_SIZE = 16  # Reduce to 8 or 4 if GPU memory is low
    
    print("⚙️  Training Configuration:")
    print(f"   Model: YOLOv8{MODEL_SIZE.upper()}")
    print(f"   Epochs: {EPOCHS}")
    print(f"   Image Size: {IMG_SIZE}")
    print(f"   Batch Size: {BATCH_SIZE}")
    print()
    
    try:
        # Initialize trainer
        trainer = FireModelTrainer(
            dataset_path=DATASET_PATH,
            model_size=MODEL_SIZE
        )
        
        # Train
        results, model_path = trainer.train(
            epochs=EPOCHS,
            imgsz=IMG_SIZE,
            batch_size=BATCH_SIZE,
            patience=50,
            augment=True,
            pretrained=True
        )
        
        if results is not None:
            # Validate
            trainer.validate(model_path)
            
            # Export (optional)
            print("\n❓ Export model? (y/n): ", end='')
            choice = input().strip().lower()
            if choice == 'y':
                trainer.export(model_path, formats=['onnx'])
            
            print("\n" + "="*80)
            print("🎉 ALL DONE!")
            print("="*80)
            print(f"\n✅ Trained model: {model_path}")
            print(f"\n💡 Next steps:")
            print(f"   1. Test with: python fire_detect_webcam_accurate.py")
            print(f"   2. Copy model to: models/fire_custom.pt")
            print(f"   3. Update config to use custom model")
            print()
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Please ensure:")
        print("   1. Dataset path is correct")
        print("   2. data.yaml exists in dataset root")
        print("   3. train/valid/test folders exist")
    
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
