# 🎯 PANDUAN LENGKAP: Mencapai Akurasi 90%+ Fire Detection

## 📋 Prerequisites

### Hardware
- ✅ **GPU**: RTX 4060 (8GB VRAM) atau lebih tinggi
- ✅ **RAM**: Minimum 16GB
- ✅ **Webcam**: 720p atau lebih tinggi

### Software
- ✅ Python 3.8+
- ✅ CUDA + cuDNN
- ✅ PyTorch with CUDA
- ✅ Ultralytics YOLOv8

## 🚀 STEP-BY-STEP IMPLEMENTATION

### STEP 1: Analisis Dataset (5 menit)

```bash
python dataset_analyzer.py
```

**Output yang harus dicek**:
- ✅ Jumlah images (minimal 400+)
- ✅ Class balance (tidak boleh terlalu imbalance)
- ✅ Bbox size distribution (jangan terlalu kecil/besar)

**Jika dataset kecil (<500 images)**:
→ Gunakan heavy augmentation
→ Training 300+ epochs
→ Model size: YOLOv8s (jangan terlalu besar)

### STEP 2: Training Ultra-Accurate Model (45-60 menit)

```bash
python train_fire_ultra_accurate.py
```

**Configuration Optimal**:
```python
MODEL_SIZE = 's'        # YOLOv8s (recommended)
EPOCHS = 300            # Lebih banyak = lebih baik
BATCH_SIZE = 32         # Optimal untuk RTX 4060
IMG_SIZE = 640
```

**Training Features**:
- ✅ Heavy augmentation (Mosaic + Mixup + CopyPaste)
- ✅ AdamW optimizer (better than SGD)
- ✅ Cosine learning rate annealing
- ✅ Label smoothing (0.1)
- ✅ Multi-scale training
- ✅ Auto-anchor optimization
- ✅ Mixed precision (FP16)

**Expected Results**:
```
mAP@0.5: ≥ 0.85 (85%)
mAP@0.5:0.95: ≥ 0.70
Precision: ≥ 0.90 (90%)
Recall: ≥ 0.85 (85%)
```

**Jika hasil <80%**:
1. Train lagi dengan epochs lebih banyak (400-500)
2. Coba model lebih besar (YOLOv8m)
3. Check dataset quality
4. Add more training data if possible

### STEP 3: Test dengan Webcam (Real-time)

```bash
python fire_detect_webcam_90percent.py
```

**Detection Features**:
- ✅ Multi-stage verification (YOLO + Color + Motion + Temporal)
- ✅ Adaptive thresholds (optimized)
- ✅ Advanced color analysis (HSV)
- ✅ Motion detection (fire flickering)
- ✅ Temporal consistency (30-frame history)
- ✅ Weighted confidence scoring

**Controls**:
- `q` = Quit
- Watch accuracy metrics in real-time

### STEP 4: Optimasi Threshold (Fine-tuning)

**Jika banyak False Positives (salah deteksi)**:

Edit `fire_detect_webcam_90percent.py`:
```python
# Naikkan thresholds
self.conf_threshold = 0.50              # Default: 0.45
self.fire_pixel_ratio_threshold = 0.25  # Default: 0.20
self.min_consistent_detections = 15     # Default: 12
self.motion_threshold = 4.0             # Default: 3.5
```

**Jika banyak False Negatives (tidak terdeteksi)**:

```python
# Turunkan thresholds
self.conf_threshold = 0.40              # Default: 0.45
self.fire_pixel_ratio_threshold = 0.15  # Default: 0.20
self.min_consistent_detections = 8      # Default: 12
```

## 🎯 TARGET METRICS

### Untuk Akurasi 90%+:

| Metric | Target | Keterangan |
|--------|--------|-----------|
| **Accuracy** | ≥ 90% | (TP + TN) / Total |
| **Precision** | ≥ 92% | Dari deteksi, berapa yang benar |
| **Recall** | ≥ 88% | Dari fire real, berapa yang terdeteksi |
| **F1-Score** | ≥ 0.90 | Harmonic mean of precision & recall |
| **FPS** | ≥ 20 | Real-time performance |

### Formula:
```
Accuracy = (True Positives + True Negatives) / Total Cases
Precision = True Positives / (True Positives + False Positives)
Recall = True Positives / (True Positives + False Negatives)
F1-Score = 2 × (Precision × Recall) / (Precision + Recall)
```

## 🐛 TROUBLESHOOTING

### Problem 1: Akurasi Training Tinggi, tapi Webcam Rendah

**Penyebab**: Overfitting atau domain mismatch

**Solusi**:
```bash
# 1. Add real webcam captures ke dataset
# 2. Train lagi dengan data webcam
# 3. Gunakan lebih banyak augmentation
```

### Problem 2: Banyak False Positives (salah deteksi)

**Contoh False Positives**:
- ❌ Orange/red objects (baju, poster)
- ❌ Lighting reflections
- ❌ Screen displays
- ❌ Skin tones

**Solusi**:
1. **Hard Negative Mining**:
   ```python
   # Collect false positive cases
   # Add them to dataset as negative samples
   # Retrain
   ```

2. **Increase thresholds**:
   ```python
   conf_threshold = 0.55  # Higher
   fire_pixel_ratio_threshold = 0.30  # Stricter
   ```

3. **Add shape analysis**:
   ```python
   # Fire has irregular shape
   # Regular objects = likely not fire
   ```

### Problem 3: API Kecil Tidak Terdeteksi

**Penyebab**: Min area terlalu besar

**Solusi**:
```python
# Lower minimum area
self.min_fire_area = 80  # Default: 150

# Lower confidence for small fires
if fire_area < 300:
    required_conf = 0.40
else:
    required_conf = 0.50
```

### Problem 4: GPU Out of Memory

**Solusi**:
```python
# Option 1: Reduce batch size
BATCH_SIZE = 16  # Default: 32

# Option 2: Reduce image size
IMG_SIZE = 480  # Default: 640

# Option 3: Use smaller model
MODEL_SIZE = 'n'  # Default: 's'
```

### Problem 5: Training Terlalu Lama

**Solusi**:
```python
# Reduce epochs (trade accuracy for speed)
EPOCHS = 150  # Default: 300

# Or use smaller model
MODEL_SIZE = 'n'  # Faster, sedikit kurang akurat
```

## 📈 EXPECTED TIMELINE

### Conservative (High Quality):
```
Day 1: Dataset analysis + First training      (2 hours)
Day 2: Evaluate + Adjust hyperparameters      (2 hours)
Day 3: Second training + Webcam testing       (2 hours)
Day 4: Fine-tuning thresholds                 (1 hour)
Day 5: Final testing + Validation             (1 hour)
────────────────────────────────────────────────────────
Total: 5 days × 1-2 hours/day = 8-10 hours
Result: 90%+ accuracy ✅
```

### Aggressive (Quick):
```
Day 1: All steps in one go                    (6 hours)
────────────────────────────────────────────────────────
Total: 1 day intensive
Result: 85-90% accuracy
```

## 🎯 VALIDATION CHECKLIST

Sebelum claim 90% accuracy, test dengan scenarios:

### ✅ Positive Cases (MUST DETECT):
- [ ] Lilin/candle
- [ ] Korek api
- [ ] Lighter flame
- [ ] Paper burning
- [ ] Alcohol flame (blue)
- [ ] Small fire (< 5cm)
- [ ] Large fire (> 20cm)
- [ ] Fire in bright lighting
- [ ] Fire in dark room
- [ ] Fire with smoke

### ✅ Negative Cases (MUST NOT DETECT):
- [ ] Orange/red clothing
- [ ] Red posters/decorations
- [ ] Sunset/sunrise light
- [ ] Screen displays (TV/monitor showing fire)
- [ ] Reflections
- [ ] Fast hand movements
- [ ] Skin tones
- [ ] Orange fruits
- [ ] Red lights

### Scoring:
```
Score = (Correctly Detected + Correctly Rejected) / Total Tests

Target: ≥ 90% (e.g., 27/30 correct)
```

## 🏆 SUCCESS CRITERIA

### Minimum untuk claim "90% Accuracy":
1. ✅ Training mAP@0.5 ≥ 0.85
2. ✅ Webcam testing accuracy ≥ 90%
3. ✅ False positive rate < 10%
4. ✅ False negative rate < 10%
5. ✅ Real-time performance (≥ 20 FPS)

### Gold Standard (95%+):
1. ✅ Training mAP@0.5 ≥ 0.90
2. ✅ Webcam testing accuracy ≥ 95%
3. ✅ False positive rate < 5%
4. ✅ False negative rate < 5%
5. ✅ Works in various conditions

## 📚 FILES SUMMARY

| File | Purpose |
|------|---------|
| `ANALYSIS_FIRE_ACCURACY.md` | Root cause analysis |
| `train_fire_ultra_accurate.py` | Advanced training script |
| `fire_detect_webcam_90percent.py` | 90% accuracy detection |
| `dataset_analyzer.py` | Dataset quality analysis |
| `GUIDE_90_PERCENT_ACCURACY.md` | This guide |

## 🎉 CONCLUSION

Dengan mengikuti panduan ini secara lengkap:

✅ **Dataset Quality**: Optimized dengan heavy augmentation
✅ **Model Quality**: YOLOv8s dengan 300 epochs training
✅ **Detection Pipeline**: Multi-stage verification
✅ **Threshold Tuning**: Optimized untuk minimal false positives

**Result: 90%+ Accuracy dapat dicapai! 🔥**

---

**Good luck! Questions? Check ANALYSIS_FIRE_ACCURACY.md for detailed explanations.**
