"""
Dataset Quality Analyzer untuk Fire Detection
Analisis mendalam dataset quality dan recommendations
"""

import cv2
import numpy as np
from pathlib import Path
import yaml
import matplotlib.pyplot as plt
from collections import Counter
import json


class FireDatasetAnalyzer:
    def __init__(self, dataset_path):
        self.dataset_path = Path(dataset_path)
        self.data = self.load_dataset_info()
        
    def load_dataset_info(self):
        with open(self.dataset_path / 'data.yaml', 'r') as f:
            return yaml.safe_load(f)
    
    def analyze_dataset(self):
        """Comprehensive dataset analysis"""
        print("\n" + "="*80)
        print("📊 FIRE DATASET ANALYSIS")
        print("="*80 + "\n")
        
        # Count images per split
        splits = ['train', 'valid', 'test']
        for split in splits:
            img_dir = self.dataset_path / split / 'images'
            label_dir = self.dataset_path / split / 'labels'
            
            images = list(img_dir.glob('*')) if img_dir.exists() else []
            labels = list(label_dir.glob('*')) if label_dir.exists() else []
            
            print(f"📁 {split.upper()}:")
            print(f"   Images: {len(images)}")
            print(f"   Labels: {len(labels)}")
            
            if len(images) != len(labels):
                print(f"   ⚠️  WARNING: Mismatch! ({len(images) - len(labels)})")
            
            # Sample analysis
            if images:
                sample_sizes = []
                for img_path in images[:50]:
                    img = cv2.imread(str(img_path))
                    if img is not None:
                        sample_sizes.append(img.shape[:2])
                
                if sample_sizes:
                    avg_h = np.mean([s[0] for s in sample_sizes])
                    avg_w = np.mean([s[1] for s in sample_sizes])
                    print(f"   Avg size: {avg_w:.0f}x{avg_h:.0f}")
            
            # Analyze labels
            if labels:
                class_counts = Counter()
                bbox_sizes = []
                
                for label_path in labels:
                    with open(label_path, 'r') as f:
                        for line in f:
                            parts = line.strip().split()
                            if len(parts) >= 5:
                                cls = int(parts[0])
                                w, h = float(parts[3]), float(parts[4])
                                class_counts[cls] += 1
                                bbox_sizes.append(w * h)
                
                print(f"   Objects: {sum(class_counts.values())}")
                for cls, count in class_counts.items():
                    cls_name = self.data['names'][cls] if cls < len(self.data['names']) else f"Class{cls}"
                    print(f"      {cls_name}: {count}")
                
                if bbox_sizes:
                    avg_size = np.mean(bbox_sizes)
                    min_size = np.min(bbox_sizes)
                    max_size = np.max(bbox_sizes)
                    print(f"   Bbox size: {avg_size:.4f} (min:{min_size:.4f}, max:{max_size:.4f})")
            
            print()
        
        # Recommendations
        print("="*80)
        print("💡 RECOMMENDATIONS")
        print("="*80)
        
        train_count = len(list((self.dataset_path / 'train' / 'images').glob('*')))
        
        if train_count < 500:
            print("⚠️  Small dataset (<500 images)")
            print("   → Use HEAVY augmentation")
            print("   → Consider YOLOv8n/s (smaller models)")
            print("   → Train for 300+ epochs")
        elif train_count < 1000:
            print("✅ Medium dataset (500-1000 images)")
            print("   → Use moderate augmentation")
            print("   → YOLOv8s recommended")
            print("   → Train for 200-300 epochs")
        else:
            print("🎉 Large dataset (1000+ images)")
            print("   → Can use YOLOv8m/l")
            print("   → Standard augmentation sufficient")
            print("   → Train for 150-200 epochs")
        
        print("\n✅ Analysis complete")


if __name__ == "__main__":
    analyzer = FireDatasetAnalyzer(r"c:\Users\NAUFAL\Downloads\fire detect with lighter.v1i.yolov8")
    analyzer.analyze_dataset()
