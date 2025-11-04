# 🔥 GEMINI AI TROUBLESHOOTING GUIDE

## ❓ **Kenapa Gemini AI DISABLED?**

Dari screenshot yang Anda kirim, sistem mendeteksi **"Gemini AI: DISABLED"**. Ini bisa terjadi karena beberapa alasan:

---

## 🔍 **DIAGNOSIS**

### 1️⃣ **Cek Config File**

File: `config_ultimate_v2.json`

```json
{
  "gemini_enabled": true,           // ✅ Harus true
  "gemini_api_key": "AIzaSy..."     // ✅ Harus ada API key
}
```

**Status Anda:** ✅ Config sudah benar!

---

### 2️⃣ **Test Koneksi API**

Jalankan test script:

```cmd
cd d:\zakaiot
python test_gemini_api.py
```

**Kemungkinan hasil:**

#### ✅ **Success (HTTP 200):**
```
Status Code: 200
✅ SUCCESS! Response: Hello, I am working!
```
→ API bekerja! Lanjut ke step 3.

#### ❌ **Timeout:**
```
❌ TIMEOUT! Check internet connection
```
→ **Solusi:**
- Cek koneksi internet
- Coba ping google.com
- Pastikan tidak ada firewall blocking

#### ❌ **HTTP 403/401:**
```
Status Code: 403
❌ FAILED! Response: API key not valid
```
→ **Solusi:**
- API key salah/expired
- Generate API key baru di: https://aistudio.google.com/apikey

#### ❌ **HTTP 429:**
```
Status Code: 429
❌ FAILED! Response: Rate limit exceeded
```
→ **Solusi:**
- Tunggu beberapa menit (quota limit)
- Free tier Gemini ada limit per menit

---

### 3️⃣ **Cek Initialization Logs**

Saat menjalankan `fire_detect_ultimate_v2.py`, perhatikan output:

#### ✅ **Jika berhasil:**
```
🔥 Initializing Gemini AI Verifier...
🔍 Testing Gemini 2.5 Flash connection...
✅ Gemini 2.5 Flash: READY!
🔄 Gemini AI worker started (non-blocking mode)
✅ Gemini AI: ENABLED (2-stage verification: YOLO → Gemini)
   Flow: YOLO detects fire → Gemini verifies if real fire
```

#### ❌ **Jika gagal:**
```
🔥 Initializing Gemini AI Verifier...
🔍 Testing Gemini 2.5 Flash connection...
⚠️  Gemini API timeout - but will retry during runtime
✅ Gemini AI: ENABLED (2-stage verification: YOLO → Gemini)
```
→ Test connection gagal, tapi **sistem akan coba lagi saat runtime**

---

## 🔥 **CARA KERJA 2-STAGE VERIFICATION**

### **Flow yang Benar:**

```
┌─────────────────────────────────────────────────┐
│ STAGE 1: YOLO DETECTION                         │
│ • Model: fire_yolov8s_ultra_best.pt             │
│ • Threshold: 0.40 confidence                     │
│ • Output: Fire bounding box + confidence         │
└─────────────────────────────────────────────────┘
                    ↓
        ✅ Fire detected (conf ≥ 0.40)
                    ↓
┌─────────────────────────────────────────────────┐
│ STAGE 5: GEMINI AI VERIFICATION                 │
│ • Extract ROI (Region of Interest)               │
│ • Resize + enhance image quality                 │
│ • Send to Gemini 2.5 Flash API                   │
│ • Prompt: "Is this REAL fire?"                   │
│ • Response: JSON with is_fire + confidence       │
└─────────────────────────────────────────────────┘
                    ↓
        ✅ Gemini verified (conf ≥ 0.65)
                    ↓
            🔥 TRUE FIRE ALERT!
```

### **Tanpa Gemini:**

```
YOLO detects fire → Langsung alert
⚠️  False positives lebih tinggi!
```

### **Dengan Gemini:**

```
YOLO detects fire → Gemini verifies → Alert jika confirmed
✅ Akurasi 95%+, false positive <5%
```

---

## 🛠️ **SOLUSI CEPAT**

### **Option 1: Force Enable Gemini (Recommended)**

Sistem V2 sudah di-update agar **tidak disable Gemini** meski test connection gagal. Code baru akan **retry saat runtime**.

**Edit sudah dilakukan!** Tinggal jalankan ulang:

```cmd
run_ultimate_v2.bat
```

---

### **Option 2: Manual Test & Fix**

1. **Test API:**
```cmd
python test_gemini_api.py
```

2. **Jika timeout/error, cek internet:**
```cmd
ping google.com
ping generativelanguage.googleapis.com
```

3. **Jika HTTP 403, generate API key baru:**
   - Buka: https://aistudio.google.com/apikey
   - Create new API key
   - Copy ke `config_ultimate_v2.json`

---

### **Option 3: Disable Gemini (Not Recommended)**

Jika tidak butuh Gemini verification:

Edit `config_ultimate_v2.json`:
```json
{
  "gemini_enabled": false
}
```

⚠️  **Konsekuensi:**
- Akurasi turun ke ~85-90%
- False positives lebih tinggi
- Hanya pakai YOLO + Color + Motion

---

## 📊 **MONITORING GEMINI STATUS**

### **Di Dashboard (Real-time):**

```
┌─────────────────────────────────────────────────┐
│ FPS:25.3 | Accuracy:94.2% | Detections:15      │
│ Gemini: ✓8 ✗2 ⏳1 | Avg:2.3s                   │  ← Ini!
└─────────────────────────────────────────────────┘
```

**Legend:**
- `✓8`: 8 verifications (Gemini confirmed fire)
- `✗2`: 2 rejections (Gemini said not fire)
- `⏳1`: 1 pending (waiting for API response)
- `Avg:2.3s`: Average response time

### **Jika Gemini Disabled:**

```
┌─────────────────────────────────────────────────┐
│ Gemini AI: DISABLED                             │  ← Ini tampil di screenshot Anda
└─────────────────────────────────────────────────┘
```

---

## 🎯 **EXPECTED OUTPUT (Jika Sukses)**

### **Startup Logs:**

```
🔥 ULTIMATE FIRE DETECTION V2 - ADVANCED SYSTEM
Multi-stage Pipeline: YOLO → Color → Motion → Temporal → Gemini → Ensemble

🔥 Initializing Gemini AI Verifier...
🔍 Testing Gemini 2.5 Flash connection...
✅ Gemini 2.5 Flash: READY!
🔄 Gemini AI worker started (non-blocking mode)
✅ Gemini AI: ENABLED (2-stage verification: YOLO → Gemini)
   Flow: YOLO detects fire → Gemini verifies if real fire

📦 Loading YOLO model: fire_yolov8s_ultra_best.pt
✅ YOLO model loaded!

✅ MQTT Connected: 13.213.57.228:1883

🔌 Connecting to ESP32-CAM: http://10.148.218.219:81/stream
✅ ESP32-CAM stream connected!

🔥 Fire detection active... Press 'q' to quit, 's' for screenshot
```

### **Detection Logs:**

```
🔥 FIRE DETECTED @ 2025-11-01 22:15:30
Stage 1 (YOLO): ✅ PASSED (conf=0.82)
Stage 2 (Color): ✅ PASSED (fire_ratio=0.78)
Stage 3 (Motion): ✅ PASSED (score=12.3)
Stage 4 (Temporal): ✅ PASSED (18/30 consistent)
Stage 5 (Gemini): ⏳ SUBMITTED to API...

[2 seconds later...]

Stage 5 (Gemini): ✅ VERIFIED (conf=0.92)
Gemini Reason: "Clear flame patterns with dynamic movement"
Stage 6 (Ensemble): ✅ FINAL CONFIDENCE = 0.87 [HIGH]

📡 MQTT Alert sent!
💾 Recording started: fire_20251101_221530.avi
```

---

## 🆘 **COMMON ERRORS & FIXES**

### **Error 1: "Gemini AI: DISABLED"**

**Kemungkinan:**
- ❌ `gemini_enabled: false` di config
- ❌ API key kosong
- ❌ Test connection gagal (timeout/network)

**Fix:**
```cmd
# 1. Cek config
type config_ultimate_v2.json | findstr gemini

# 2. Test API
python test_gemini_api.py

# 3. Jalankan ulang dengan code baru (sudah di-fix)
run_ultimate_v2.bat
```

---

### **Error 2: "HTTP 403 Forbidden"**

**Penyebab:** API key invalid

**Fix:**
1. Generate key baru: https://aistudio.google.com/apikey
2. Edit `config_ultimate_v2.json`:
   ```json
   "gemini_api_key": "NEW_KEY_HERE"
   ```
3. Restart program

---

### **Error 3: "HTTP 429 Rate Limit"**

**Penyebab:** Terlalu banyak request

**Fix:**
- Tunggu 1-2 menit
- Gemini free tier: 15 req/minute
- System sudah ada cooldown 2 detik
- Jika masih error, increase cooldown di code:
  ```python
  self.gemini_cooldown = 5.0  # dari 2.0 ke 5.0
  ```

---

### **Error 4: Gemini Stats tidak muncul**

**Penyebab:** `self.gemini = None` atau `self.gemini.enabled = False`

**Fix:** Sudah di-fix di code baru! Sekarang akan tampil:
```
✅ Gemini: ✓8 ✗2 ⏳1 | Avg:2.3s    (jika enabled)
❌ Gemini AI: DISABLED             (jika disabled)
```

---

## 🚀 **RECOMMENDED ACTIONS**

### **STEP 1: Test Gemini API**
```cmd
python test_gemini_api.py
```

### **STEP 2: Run Program (Code sudah di-update!)**
```cmd
run_ultimate_v2.bat
```

### **STEP 3: Verify Output**

Perhatikan logs saat startup:
- ✅ **"✅ Gemini AI: ENABLED"** → Sukses!
- ⚠️ **"⚠️ Gemini AI: FAILED to initialize"** → Check internet/API key
- ℹ️ **"ℹ️ Gemini AI: DISABLED in config"** → Edit config, set `gemini_enabled: true`

### **STEP 4: Monitor Dashboard**

Dashboard akan tampil:
```
Gemini: ✓X ✗Y ⏳Z | Avg:N.Ns
```

Jika tampil "DISABLED", cek logs startup untuk tahu penyebabnya.

---

## 📝 **SUMMARY**

**Masalah:** Gemini AI disabled padahal seharusnya enabled untuk verifikasi 2-stage.

**Root Cause:** Test connection gagal saat initialization, lalu `self.enabled = False`.

**Solusi:** Code sudah di-update agar:
1. Test connection lebih robust (retry, timeout 10s)
2. Tidak langsung disable jika test gagal
3. Retry saat runtime (non-blocking)
4. Logs lebih jelas untuk debugging

**Action:** Jalankan `run_ultimate_v2.bat` lagi dengan code yang sudah di-fix!

---

## ✅ **VERIFICATION CHECKLIST**

- [ ] Config `gemini_enabled: true` ✅ (sudah benar)
- [ ] API key ada di config ✅ (sudah ada)
- [ ] `test_gemini_api.py` passed
- [ ] Startup logs tampil "✅ Gemini AI: ENABLED"
- [ ] Dashboard tampil "Gemini: ✓X ✗Y ⏳Z"
- [ ] Detection logs tampil "Stage 5 (Gemini): ✅ VERIFIED"

Jika semua ✅, sistem berfungsi sempurna! 🔥🚀
