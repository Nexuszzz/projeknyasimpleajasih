# 🔄 GPU Switch Guide - CPU ke GPU (RTX 4060)

**Cara cek dan switch dari CPU ke GPU untuk training**

---

## 🔍 Step 1: Cek Status Sekarang

### **Jalankan Check Script:**

```bash
python check_gpu.py
```

### **Hasil A: GPU Detected ✅**

```
✅ RESULT: GPU READY FOR TRAINING!

💡 Your RTX 4060 will be used automatically
   Expected training time: ~15-20 minutes (100 epochs)
```

**Action**: 
- ✅ GPU sudah terdeteksi!
- ✅ Training otomatis pakai GPU
- ✅ Tidak perlu fix apapun

**Lanjut ke Step 3** (Optimasi RTX 4060)

---

### **Hasil B: GPU TIDAK Detected ❌**

```
❌ GPU tidak terdeteksi!

⚠️  RUNNING ON CPU MODE
⏱️  CPU Training Time: ~3-5 hours (vs 15-20 min on GPU)
```

**Action**:
- ❌ Training pakai CPU (LAMBAT!)
- ⚠️ Harus fix PyTorch installation
- 🔧 Lanjut ke Step 2

---

## 🔧 Step 2: Fix GPU Support (Jika GPU Tidak Detected)

### **Method A: Automatic Fix (Recommended)**

```bash
.\fix_gpu_support.bat
```

**Script akan:**
1. ✅ Uninstall PyTorch lama (CPU-only version)
2. ✅ Install PyTorch baru dengan CUDA 12.1 support
3. ✅ Verify installation

**Expected Output:**
```
Step 1: Uninstalling old PyTorch... ✅
Step 2: Installing PyTorch with CUDA 12.1... ✅
Step 3: Verifying installation...

✅ PyTorch: 2.1.0+cu121
✅ CUDA Available: True
✅ CUDA Version: 12.1
✅ GPU Name: NVIDIA GeForce RTX 4060
```

---

### **Method B: Manual Fix**

**1. Uninstall old PyTorch:**
```bash
pip uninstall torch torchvision torchaudio
```

**2. Install PyTorch with CUDA:**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**3. Verify:**
```bash
python check_gpu.py
```

---

### **Troubleshooting: Jika Masih Tidak Detect**

#### **Problem 1: NVIDIA Driver tidak terinstall**

**Check:**
```bash
nvidia-smi
```

**Expected:**
```
+-----------------------------------------------------------------------------------------+
| NVIDIA-SMI 555.99       Driver Version: 555.99       CUDA Version: 12.5              |
|-----------------------------------------+------------------------+----------------------+
| GPU  Name                 Persistence-M | Bus-Id          Disp.A | Volatile Uncorr. ECC |
| Fan  Temp   Perf          Pwr:Usage/Cap |           Memory-Usage | GPU-Util  Compute M. |
|                                         |                        |               MIG M. |
|=========================================+========================+======================|
|   0  NVIDIA GeForce RTX 4060      Off   |   00000000:01:00.0  On |                  N/A |
|  0%   35C    P8             10W /  115W |     450MiB /   8188MiB |      2%      Default |
|                                         |                        |                  N/A |
+-----------------------------------------+------------------------+----------------------+
```

**If Error:**
```
'nvidia-smi' is not recognized as an internal or external command
```

**Solution:**
1. Download NVIDIA Driver: https://www.nvidia.com/Download/index.aspx
2. Select: RTX 4060, Windows 11/10
3. Install driver
4. Restart computer
5. Run `nvidia-smi` again

---

#### **Problem 2: CUDA Toolkit tidak terinstall**

**Download:**
- https://developer.nvidia.com/cuda-downloads
- Select: Windows, x86_64, 10/11, exe (local)

**Install:**
1. Run installer
2. Choose "Express Installation"
3. Wait ~5-10 minutes
4. Restart computer

---

#### **Problem 3: PyTorch CUDA version mismatch**

**Check CUDA version:**
```bash
nvidia-smi
```

Look for "CUDA Version: 12.5" (example)

**Install matching PyTorch:**
- CUDA 12.1: `pip install torch --index-url https://download.pytorch.org/whl/cu121`
- CUDA 11.8: `pip install torch --index-url https://download.pytorch.org/whl/cu118`

---

## 🔄 Step 3: Stop & Switch Training

### **Scenario A: Training Sudah Jalan di CPU**

**Workflow:**

```
[Training Running on CPU]
    ↓
1. Tekan Ctrl+C  ← Stop training
    ↓
2. Run: python check_gpu.py  ← Cek GPU
    ↓
3. If GPU not detected:
   Run: .\fix_gpu_support.bat  ← Fix PyTorch
    ↓
4. Run: python check_gpu.py  ← Verify GPU ready
    ↓
5. Run: python train_fire_rtx4060.py  ← Start NEW training with GPU
    ↓
[Training dengan GPU (FAST!)]
```

**Note:** 
- ⚠️ Training harus **start from scratch** (tidak bisa resume dari CPU checkpoint)
- ✅ Tapi dengan GPU, training cuma ~15-20 menit (vs 3-5 jam di CPU)

---

### **Scenario B: Belum Mulai Training**

**Workflow:**

```
1. Run: python check_gpu.py  ← Cek GPU dulu
    ↓
2. If GPU detected: ✅
   Run: python train_fire_rtx4060.py
    ↓
3. If GPU NOT detected: ❌
   Run: .\fix_gpu_support.bat
   Then: python train_fire_rtx4060.py
```

---

## ⚡ Step 4: Training dengan RTX 4060 (OPTIMIZED)

### **Option A: Optimized Script (Recommended)**

```bash
python train_fire_rtx4060.py
```

**Optimizations:**
- ✅ Batch size: 32 (2x faster)
- ✅ Auto GPU detection
- ✅ OOM error handling
- ✅ Performance monitoring

**Expected Performance:**
```
⚙️  RTX 4060 Optimized Settings:
   Model: YOLOv8N
   Epochs: 100
   Batch Size: 32
   Expected Time: ~12-18 minutes

📊 GPU Memory: 8.00 GB
   Batch 32: ~3-4 GB usage ✅
   GPU Utilization: 90-95% ✅
```

---

### **Option B: Standard Script**

```bash
python train_fire_model_custom.py
```

**Default settings:**
- Batch size: 16
- Time: ~20-30 minutes

---

## 📊 Performance Comparison

### **CPU vs GPU Training (100 epochs, 759 images):**

| Hardware | Batch Size | Time per Epoch | Total Time | Speed |
|----------|------------|----------------|------------|-------|
| **CPU (i7)** | 8 | ~2-3 min | **3-5 hours** | 1x |
| **RTX 4060 (Default)** | 16 | ~12-15 sec | **20-30 min** | **10x** |
| **RTX 4060 (Optimized)** | 32 | ~8-10 sec | **15-20 min** | **15x** |

---

## 🎯 Recommended Workflow

### **First Time Setup:**

```bash
# 1. Check GPU
python check_gpu.py

# 2. If GPU not detected, fix it
.\fix_gpu_support.bat

# 3. Verify GPU ready
python check_gpu.py

# 4. Start training with RTX 4060 optimization
python train_fire_rtx4060.py
```

**Time:** ~5-10 minutes setup + 15-20 minutes training = **25-30 minutes total**

---

### **If Training Already Running on CPU:**

```bash
# 1. Stop current training
[Ctrl+C]

# 2. Fix GPU
.\fix_gpu_support.bat

# 3. Start NEW training with GPU
python train_fire_rtx4060.py
```

**Note:** Tidak bisa resume dari CPU checkpoint, tapi GPU jauh lebih cepat!

---

## 💾 Checkpoint Compatibility

### **CPU Checkpoint → GPU: ❌ Not Recommended**

```python
# CPU trained checkpoint
cpu_model = "fire_training/.../weights/last.pt"

# Loading on GPU might have issues
# Better to train fresh on GPU (faster anyway)
```

### **GPU Checkpoint → GPU: ✅ OK**

```python
# Resume GPU training from GPU checkpoint
python resume_training.py  # ✅ Works perfectly
```

---

## 🔥 RTX 4060 Optimization Tips

### **Maximize Performance:**

**1. Increase Batch Size (if possible)**
```python
BATCH_SIZE = 32  # Default optimized
# or
BATCH_SIZE = 48  # If memory allows
# or
BATCH_SIZE = 64  # Maximum for 8GB VRAM
```

**2. Try Larger Model (RTX 4060 can handle it)**
```python
MODEL_SIZE = 's'  # Small model (better accuracy, still fast)
# or
MODEL_SIZE = 'm'  # Medium model (best balance for RTX 4060)
```

**3. Mixed Precision Training (Already Enabled)**
```python
'amp': True  # Automatic Mixed Precision = Faster + Less VRAM
```

**4. Close Other GPU Applications**
- Chrome/Edge (if using GPU acceleration)
- Games
- Video editing software
- Other deep learning processes

---

## 🧪 Test GPU Before Long Training

### **Quick Test (10 epochs, ~2 minutes):**

Edit `train_fire_rtx4060.py`:
```python
EPOCHS = 10  # Quick test
```

Run:
```bash
python train_fire_rtx4060.py
```

**Expected:**
```
Epoch 1/10: ~10 sec ✅
Epoch 2/10: ~10 sec ✅
...
Total: ~2 minutes ✅
```

**If successful:**
- ✅ GPU working properly
- ✅ No memory issues
- ✅ Can proceed with full training (100 epochs)

---

## ✅ Quick Reference

| Task | Command |
|------|---------|
| **Check GPU** | `python check_gpu.py` |
| **Fix GPU** | `.\fix_gpu_support.bat` |
| **Train with RTX 4060** | `python train_fire_rtx4060.py` |
| **Stop Training** | `Ctrl + C` |
| **Resume Training** | `python resume_training.py` |
| **Test Detection** | `python fire_detect_webcam_accurate.py` |

---

## 📝 Summary

### **Jawaban untuk Pertanyaan Anda:**

**Q: Sekarang pakai CPU atau GPU?**
- Run: `python check_gpu.py` untuk cek

**Q: Kalau stop, bisa switch ke GPU?**
- ✅ Ya, tapi harus **start fresh** (tidak resume dari CPU checkpoint)
- ✅ Dengan RTX 4060, training cuma ~15-20 menit (worth it!)

**Q: RTX 4060 optimal settings?**
- ✅ Batch size: 32 (instead of default 16)
- ✅ Expected time: 15-20 minutes (100 epochs)
- ✅ GPU utilization: 90-95%

### **Best Practice:**

```
1. Check GPU: python check_gpu.py
2. Fix if needed: .\fix_gpu_support.bat
3. Train optimized: python train_fire_rtx4060.py
4. Enjoy 10-15x speedup! 🚀
```

---

**RTX 4060 adalah GPU yang powerful untuk training ini!** 🔥⚡
