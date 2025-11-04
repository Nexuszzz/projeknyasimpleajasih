# 🔄 Training Resume Guide - Stop & Continue Training

**Cara menghentikan dan melanjutkan training**

---

## 🛑 Cara Menghentikan Training

### **Saat Training Berjalan:**

```
Tekan: Ctrl + C
```

**Output:**
```
⚠️  Training interrupted!
Epoch 45/100 stopped
```

**Yang Tersimpan:**
```
fire_training/
└── fire_yolov8n_20251028_083000/
    └── weights/
        ├── best.pt      ✅ Model terbaik sejauh ini
        └── last.pt      ✅ Checkpoint terakhir (epoch 45)
```

---

## ✅ Training Akan Otomatis Menyimpan

YOLOv8 **auto-save** setiap epoch:

| File | Deskripsi | Kapan Disimpan |
|------|-----------|----------------|
| `best.pt` | Model dengan mAP50 tertinggi | Setiap kali ada improvement |
| `last.pt` | Checkpoint terakhir | **Setiap epoch** |

**Contoh:**
```
Epoch 1/100  → last.pt saved (epoch 1)
Epoch 2/100  → last.pt saved (epoch 2), best.pt updated
Epoch 3/100  → last.pt saved (epoch 3)
...
[Ctrl+C di epoch 45]
Epoch 45/100 → last.pt saved (epoch 45) ✅
```

---

## 🔄 Cara Resume Training

### **Option 1: Script Otomatis (Recommended)**

```bash
python resume_training.py
```

**Script akan:**
1. ✅ Auto-detect semua checkpoint
2. ✅ Tampilkan list dengan info lengkap
3. ✅ Anda pilih checkpoint mana
4. ✅ Resume training dari situ

**Example Output:**
```
╔══════════════════════════════════════════════════════════════════════════════╗
║                   🔄 RESUME FIRE DETECTION TRAINING 🔄                       ║
╚══════════════════════════════════════════════════════════════════════════════╝

📂 Available Checkpoints:

[1] fire_yolov8n_20251028_083000
    Size: 6.2 MB
    Modified: 2025-10-28 08:45:30
    Path: fire_training\fire_yolov8n_20251028_083000\weights\last.pt

[2] fire_yolov8n_20251027_143000
    Size: 6.1 MB
    Modified: 2025-10-27 15:20:15
    Path: fire_training\fire_yolov8n_20251027_143000\weights\last.pt

Select checkpoint (1-2): 1

✅ Auto-selected: fire_yolov8n_20251028_083000

📊 CHECKPOINT INFO
================================================================================
Run: fire_yolov8n_20251028_083000
Path: fire_training\fire_yolov8n_20251028_083000\weights\last.pt

Continue? (y/n): y

🔄 RESUMING TRAINING
================================================================================
📂 Resuming from checkpoint: epoch 45/100
🚀 Continuing training...

Epoch 46/100  ...
Epoch 47/100  ...
...
Epoch 100/100 ✅

✅ TRAINING RESUMED AND COMPLETED!
```

---

### **Option 2: Manual dengan Code**

Edit `train_fire_model_custom.py`, ubah di bagian `main()`:

```python
# Resume training
results, model_path = trainer.train(
    epochs=100,
    imgsz=640,
    batch_size=16,
    patience=50,
    augment=True,
    pretrained=True,
    resume=True,  # ✅ Set True untuk resume
    resume_from="fire_training/fire_yolov8n_20251028_083000/weights/last.pt"  # Path ke checkpoint
)
```

Atau biarkan `resume_from=None` untuk auto-detect checkpoint terbaru:

```python
results, model_path = trainer.train(
    resume=True,  # ✅ Auto-detect checkpoint terbaru
)
```

---

## ⏱️ Estimasi Waktu Training

### **YOLOv8n (Dataset 759 images):**

| Total Epochs | Time per Epoch | Total Time |
|--------------|----------------|------------|
| 100 epochs | ~12-18 seconds | **~20-30 minutes** |
| 200 epochs | ~12-18 seconds | **~40-60 minutes** |

**Hardware:**
- **GPU (RTX 3060)**: ~12 sec/epoch → 20 mins total
- **GPU (GTX 1060)**: ~18 sec/epoch → 30 mins total
- **CPU Only**: ~2-3 min/epoch → 3-5 hours total ⚠️

---

## 💡 Rekomendasi

### **Jika Training Lama:**

**Scenario 1: Mau pause untuk istirahat**
```
✅ Ctrl+C setelah epoch selesai
✅ Resume nanti dengan: python resume_training.py
✅ Progress tidak hilang!
```

**Scenario 2: Laptop mau dimatikan**
```
✅ Ctrl+C untuk stop training
✅ Matikan laptop
✅ Nanti nyalakan lagi dan resume
✅ Checkpoint tersimpan di fire_training/
```

**Scenario 3: Error atau crash**
```
✅ Checkpoint last.pt masih ada
✅ Resume dari checkpoint terakhir
✅ Training continue from last epoch
```

---

## 🎯 Tips Training

### **1. Batch Training (Bertahap)**

**Phase 1: Test Training (10 epochs)**
```python
EPOCHS = 10  # Test dulu
```
- Tujuan: Cek apakah setup benar
- Waktu: ~2-3 menit
- Validasi: Lihat apakah loss turun

**Phase 2: Short Training (50 epochs)**
```python
EPOCHS = 50
```
- Tujuan: Cek performa awal
- Waktu: ~10-15 menit
- Validasi: mAP50 > 0.60

**Phase 3: Full Training (100+ epochs)**
```python
EPOCHS = 100  # atau 200
```
- Tujuan: Maximum accuracy
- Waktu: ~20-30 menit (100) atau ~40-60 menit (200)
- Validasi: mAP50 > 0.80

---

### **2. Monitor Progress**

**Check training progress real-time:**

```bash
# Di terminal, Anda akan lihat:
Epoch  GPU_mem  box_loss  cls_loss  dfl_loss  Instances  Size
1/100    2.5G     1.234     0.567     1.123       145     640
2/100    2.5G     1.012     0.489     0.998       132     640
...

# Loss turun = good ✅
# Loss naik terus = problem ❌
```

**Good Training:**
```
Epoch 1:  box_loss=1.234
Epoch 10: box_loss=0.834  ✅ Turun
Epoch 20: box_loss=0.534  ✅ Turun
Epoch 50: box_loss=0.234  ✅ Turun
```

**Problem:**
```
Epoch 1:  box_loss=1.234
Epoch 10: box_loss=1.456  ❌ Naik!
Epoch 20: box_loss=1.678  ❌ Masih naik!

→ Ada masalah dengan dataset atau learning rate
```

---

### **3. Early Stopping**

Training akan **auto-stop** jika tidak ada improvement:

```python
patience=50  # Stop jika 50 epoch tanpa improvement
```

**Example:**
```
Epoch 60: mAP50=0.834  ← Best
Epoch 61: mAP50=0.832
Epoch 62: mAP50=0.831
...
Epoch 110: mAP50=0.830  ← 50 epochs no improvement

🛑 Early stopping triggered!
✅ Best model: epoch 60 (mAP50=0.834)
```

---

## 📊 Checkpoint Management

### **List All Checkpoints:**

```bash
dir fire_training\*\weights\*.pt /s
```

**Output:**
```
fire_training\fire_yolov8n_20251028_083000\weights\best.pt
fire_training\fire_yolov8n_20251028_083000\weights\last.pt
```

### **Check Checkpoint Info:**

```python
from ultralytics import YOLO
model = YOLO('fire_training/fire_yolov8n_20251028_083000/weights/last.pt')
print(model.info())  # Show model details
```

---

## 🔧 Troubleshooting

### **Problem: Checkpoint not found**

```
❌ No checkpoint found!
```

**Solution:**
1. Check if training was started before:
   ```bash
   dir fire_training
   ```
2. If empty, run fresh training first:
   ```bash
   python train_fire_model_custom.py
   ```

---

### **Problem: Out of memory during resume**

```
RuntimeError: CUDA out of memory
```

**Solution:**
Reduce batch size in `resume_training.py`:
```python
BATCH_SIZE = 8  # Dari 16 ke 8
# atau
BATCH_SIZE = 4  # Untuk GPU kecil
```

---

### **Problem: Resume doesn't work**

```
❌ Resume failed
```

**Solution:**
1. Use fresh training instead:
   ```python
   resume=False  # Start from scratch
   ```
2. Or manually load checkpoint:
   ```python
   resume_from="path/to/last.pt"  # Specify exact path
   ```

---

## ✅ Best Practices

### **DO ✅**

1. ✅ **Let epoch finish** sebelum Ctrl+C
   - Tunggu epoch selesai save
   - Lihat "Epoch X/100" selesai

2. ✅ **Backup checkpoints** jika penting
   ```bash
   copy fire_training\fire_yolov8n_20251028_083000\weights\best.pt backup\
   ```

3. ✅ **Monitor loss** selama training
   - Loss harus turun gradually
   - Jika loss naik terus, ada masalah

4. ✅ **Use resume script** untuk simplicity
   ```bash
   python resume_training.py
   ```

### **DON'T ❌**

1. ❌ **Jangan force close** di tengah epoch
   - Checkpoint bisa corrupt
   - Tunggu epoch finish

2. ❌ **Jangan hapus folder fire_training**
   - Semua progress hilang
   - Backup dulu jika perlu cleanup

3. ❌ **Jangan mix model sizes**
   ```python
   # Training pertama: YOLOv8n
   # Resume: YOLOv8s  ❌ Error!
   
   # Harus sama:
   MODEL_SIZE = 'n'  # Consistent
   ```

---

## 📝 Summary

| Action | Command | Time |
|--------|---------|------|
| **Start Training** | `python train_fire_model_custom.py` | 20-30 min |
| **Stop Training** | `Ctrl + C` | Instant |
| **Resume Training** | `python resume_training.py` | Continue from last |
| **Check Progress** | Lihat terminal output | Real-time |

**Key Points:**
- ✅ Training auto-save setiap epoch
- ✅ Ctrl+C aman (checkpoint tersimpan)
- ✅ Resume kapan saja dengan `resume_training.py`
- ✅ Progress tidak hilang
- ✅ Best model selalu tersimpan

**Jadi tenang saja kalau perlu pause training!** 🔥✨
