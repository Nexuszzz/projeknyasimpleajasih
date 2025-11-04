# 📱 PANDUAN INTEGRASI WHATSAPP PHOTO - FIRE DETECTION

## ✅ PERBAIKAN YANG SUDAH DILAKUKAN

### 1. **Modifikasi `fire_detect_ultimate.py`**
File Python untuk deteksi api sudah diupdate dengan fitur:
- ✅ Import WhatsApp helper module
- ✅ Konfigurasi proxy server URL
- ✅ Cooldown mechanism (60 detik antar notifikasi)
- ✅ Fungsi `_send_whatsapp_photo()` untuk mengirim foto
- ✅ Otomatis kirim foto ketika api terdeteksi

### 2. **Update `config_ultimate.json`**
Konfigurasi sudah ditambahkan:
```json
{
  "whatsapp_enabled": true,
  "whatsapp_cooldown": 60,
  "proxy_server_url": "http://localhost:8080"
}
```

---

## 🔄 ALUR SISTEM LENGKAP

```
ESP32-CAM → Python Fire Detection → Proxy Server → WhatsApp Server → Recipients
    ↓              ↓                      ↓               ↓
 Stream       YOLO + Gemini          Save Photo      Send to WA
                                    MQTT Publish
```

### **Detail Alur:**

1. **ESP32-CAM Streaming**
   - ESP32-CAM stream video: `http://10.75.111.108:81/stream`
   - Python membaca frame via OpenCV

2. **Fire Detection (Python)**
   - YOLO deteksi api dengan confidence > 0.45
   - Multi-stage verification (color, motion, temporal)
   - Gemini AI optional verification

3. **WhatsApp Photo Sending**
   - Frame di-encode ke JPEG (quality 90%)
   - POST ke proxy server: `/api/fire-detection`
   - Include metadata: confidence, bbox, gemini score

4. **Proxy Server Processing**
   - Simpan foto ke disk: `uploads/fire-detections/fire_xxx.jpg`
   - Publish ke MQTT topic: `lab/zaks/fire_photo`
   - Payload include full path file

5. **WhatsApp Server (Baileys)**
   - Subscribe MQTT topic `lab/zaks/fire_photo`
   - Baca foto dari disk (atau download via HTTP)
   - Kirim ke semua recipients dengan caption lengkap

---

## 🚀 CARA MENJALANKAN SISTEM

### **Prerequisites:**
1. ✅ ESP32-CAM sudah streaming (IP: 10.75.111.108)
2. ✅ MQTT Broker running (13.213.57.228:1883)
3. ✅ Proxy server ready
4. ✅ WhatsApp server connected
5. ✅ Recipients sudah dikonfigurasi

### **Step 1: Start Proxy Server**
```powershell
# Terminal 1
cd d:\IotCobwengdev-backup-20251103-203857\proxy-server
npm start
```

**Expected Output:**
```
🚀 Proxy server running on port 8080
✅ Connected to MQTT broker
📥 Subscribed to: lab/zaks/#
```

### **Step 2: Start WhatsApp Server**
```powershell
# Terminal 2
cd d:\IotCobwengdev-backup-20251103-203857\whatsapp-server
npm start
```

**Expected Output:**
```
🚀 WhatsApp Baileys Server
📡 Running on http://localhost:3001
✅ MQTT Connected
```

### **Step 3: Connect WhatsApp (via Web Dashboard)**
1. Buka browser: `http://localhost:5173`
2. Masuk ke **WhatsApp Settings**
3. Masukkan nomor HP: `628xxxxxxxxxx`
4. Click "Generate Pairing Code"
5. Masukkan code di WhatsApp app
6. Tunggu status menjadi **Connected ✅**

### **Step 4: Add Recipients**
Di dashboard WhatsApp Settings:
1. Click "Add Recipient"
2. Masukkan nomor (contoh: `6281234567890`)
3. Masukkan nama (contoh: `Admin Lab`)
4. Click "Add"

### **Step 5: Start Fire Detection**
```powershell
# Terminal 3
cd d:\zakaiot
python fire_detect_ultimate.py
```

**Expected Output:**
```
================================================================================
🔥 ULTIMATE FIRE DETECTION - ALL-IN-ONE SYSTEM
================================================================================

✅ Device: GPU - NVIDIA GeForce RTX 4060
✅ Model loaded!
✅ WhatsApp helper loaded successfully

Configuration:
  Source: ESP32-CAM
  Multi-stage: ENABLED (90% accuracy)
  Gemini AI: DISABLED
  MQTT: DISABLED
  WhatsApp Photo: ENABLED ✅
    - Cooldown: 60s
    - Proxy: http://localhost:8080
================================================================================

✅ Source ready!
⌨️  Press 'q' to quit
💡 Waiting for frames from ESP32-CAM...
```

---

## 🧪 TESTING FIRE DETECTION

### **Test 1: Simulasi Api**
1. Nyalakan ESP32-CAM
2. Jalankan fire detection
3. Tunjukkan api/flame ke kamera
4. Tunggu deteksi...

**Expected Log:**
```
✅ First frame received! (640x480)
🔥 Starting detection...

📱 Sending fire photo to WhatsApp...
   ✅ Photo sent successfully! ID: fire_1730678400_abc123
   📊 Total WhatsApp alerts: 1
```

### **Test 2: Check WhatsApp**
- Recipients akan menerima:
  - 📸 **Foto dengan bounding box merah**
  - 📊 **Caption lengkap:**
    ```
    🔥 DETEKSI API DENGAN BUKTI FOTO!

    ⚠️ PERINGATAN: API TERDETEKSI

    📊 Tingkat Keyakinan:
    🎯 YOLO Detection: 87.5%
    
    📷 Sumber:
    📍 Camera: fire-ult-xxxxx
    🌐 IP Address: 10.75.111.108
    
    ⏰ Waktu Deteksi:
    Senin, 4 November 2025, 05:45:30
    ```

### **Test 3: Cooldown Mechanism**
- Deteksi api lagi dalam 60 detik
- Foto **TIDAK akan dikirim** (cooldown aktif)
- Setelah 60 detik, foto akan dikirim lagi

---

## 🔧 TROUBLESHOOTING

### ❌ **Problem 1: "WhatsApp helper not available"**

**Solusi:**
```powershell
# Check file ada
dir d:\zakaiot\fire_whatsapp_helper.py

# Jika tidak ada, copy dari backup
copy d:\IotCobwengdev-backup-20251103-203857\fire_whatsapp_helper.py d:\zakaiot\
```

### ❌ **Problem 2: "Connection error: Cannot reach proxy server"**

**Penyebab:** Proxy server tidak running

**Solusi:**
```powershell
# Check proxy server
curl http://localhost:8080/health

# Expected response:
# {"status":"ok","mqtt":"connected","clients":1}

# Jika error, restart proxy server
cd d:\IotCobwengdev-backup-20251103-203857\proxy-server
npm start
```

### ❌ **Problem 3: "Failed to connect to ESP32-CAM"**

**Penyebab:** ESP32-CAM offline atau IP salah

**Solusi:**
1. Check ESP32-CAM power
2. Check IP via browser: `http://10.75.111.108:81/stream`
3. Update config jika IP berubah:
   ```json
   {
     "esp32_cam_url": "http://NEW_IP:81/stream"
   }
   ```

### ❌ **Problem 4: Foto tidak sampai WhatsApp**

**Debug Steps:**

1. **Check Proxy Server Log:**
   ```
   Terminal 1 (Proxy):
   🔥 Fire detection logged: fire_xxx
   ✅ Fire photo published to MQTT topic: lab/zaks/fire_photo
   ```

2. **Check WhatsApp Server Log:**
   ```
   Terminal 2 (WhatsApp):
   📸 Handling fire detection with photo...
   ✅ Downloaded photo via HTTP (45678 bytes)
   📤 Sending photo to Admin Lab...
   ✅ Fire photo alert sent to Admin Lab
   ```

3. **Check Recipients:**
   ```powershell
   # Via API
   curl http://localhost:3001/api/whatsapp/recipients
   
   # Expected:
   # {"recipients":[{"id":"xxx","phoneNumber":"6281234567890","name":"Admin Lab"}]}
   ```

4. **Check WhatsApp Connection:**
   ```powershell
   curl http://localhost:3001/api/whatsapp/status
   
   # Expected:
   # {"status":"connected","connected":true}
   ```

### ❌ **Problem 5: "HTTP 500: Internal Server Error"**

**Penyebab:** Proxy server error saat save file

**Solusi:**
```powershell
# Check uploads directory
cd d:\IotCobwengdev-backup-20251103-203857\proxy-server
dir uploads\fire-detections

# Create if not exists
mkdir uploads\fire-detections

# Check permissions
icacls uploads\fire-detections
```

---

## 📊 MONITORING & LOGS

### **File Locations:**
```
d:\zakaiot\
├── fire_detect_ultimate.py      # Fire detection script
├── fire_whatsapp_helper.py      # WhatsApp integration
├── config_ultimate.json          # Configuration
└── detections/                   # Local detection saves

d:\IotCobwengdev-backup-20251103-203857\
├── proxy-server\
│   ├── server.js
│   └── uploads\fire-detections\  # Saved fire photos
└── whatsapp-server\
    ├── server.js
    ├── auth_info\                # WhatsApp session
    └── recipients.json           # WhatsApp recipients
```

### **Check Logs:**
```powershell
# Fire Detection Logs
python fire_detect_ultimate.py > fire_detection.log 2>&1

# Proxy Server Logs
cd proxy-server
npm start > proxy.log 2>&1

# WhatsApp Server Logs
cd whatsapp-server
npm start > whatsapp.log 2>&1
```

---

## ⚙️ KONFIGURASI LANJUTAN

### **Adjust Cooldown:**
Edit `config_ultimate.json`:
```json
{
  "whatsapp_cooldown": 120  // 2 menit
}
```

### **Change Detection Threshold:**
```json
{
  "conf_threshold": 0.35,        // Lower = lebih sensitif
  "high_conf_threshold": 0.55,
  "critical_conf_threshold": 0.75
}
```

### **Enable MQTT for IoT Devices:**
```json
{
  "mqtt_enabled": true
}
```

### **Enable Gemini AI:**
```json
{
  "gemini_enabled": true,
  "gemini_api_key": "YOUR_GEMINI_API_KEY"
}
```

---

## 📈 PERFORMANCE TIPS

### **1. Optimize Frame Processing**
Jika FPS rendah, turunkan resolusi:
```python
# Di fire_detect_ultimate.py, method _esp32_stream
# Resize frame sebelum processing
frame = cv2.resize(frame, (640, 480))
```

### **2. Reduce Photo Size**
Edit `fire_whatsapp_helper.py`:
```python
# Line 155: Turunkan JPEG quality
encode_params = [cv2.IMWRITE_JPEG_QUALITY, 75]  # dari 90 ke 75
```

### **3. Skip Frames**
Process setiap N frames:
```python
frame_count = 0
if frame_count % 2 == 0:  # Process every 2nd frame
    dets = self.detect(frame)
frame_count += 1
```

---

## 🎯 SUMMARY

### **Komponen yang Harus Running:**
- ✅ ESP32-CAM (streaming)
- ✅ Proxy Server (port 8080)
- ✅ WhatsApp Server (port 3001)
- ✅ Fire Detection Script (Python)

### **Flow Data:**
```
ESP32 → Python → Proxy → MQTT → WhatsApp → Recipients
         YOLO    HTTP    Pub/Sub  Baileys
```

### **Test Checklist:**
- [ ] ESP32-CAM streaming visible
- [ ] Proxy server health check OK
- [ ] WhatsApp connected via pairing code
- [ ] Recipients added (min 1)
- [ ] Fire detection running
- [ ] Simulate fire → photo received ✅

---

## 📞 SUPPORT

Jika masih ada masalah:

1. **Screenshot error messages**
2. **Copy paste logs** dari ketiga terminal
3. **Check semua prerequisites**
4. **Verify network connectivity**

**Common Issues & Quick Fixes:**
- ESP32 offline → Restart ESP32, check power
- Proxy error → `npm install`, restart server
- WhatsApp disconnect → Re-pair dengan code baru
- No recipients → Add via web dashboard

---

**🔥 SISTEM SIAP DIGUNAKAN! 🔥**

Ketika api terdeteksi, foto otomatis dikirim ke WhatsApp! ✅
