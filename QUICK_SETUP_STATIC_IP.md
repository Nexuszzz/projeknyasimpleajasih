# 🚀 QUICK SETUP - IP ESP32 TETAP (5 MENIT)

## 📝 **CHECKLIST SETUP**

### ✅ **Step 1: Cek Gateway Router Anda**

Buka **CMD** (Windows) dan ketik:
```cmd
ipconfig
```

Cari baris:
```
Default Gateway . . . . . . . . . : 192.168.1.1
```

📝 **Catat gateway Anda:** `_________________`

---

### ✅ **Step 2: Pilih IP Static untuk ESP32**

Berdasarkan gateway Anda, pilih IP yang **1 subnet**:

| Gateway Router | IP Static ESP32-CAM (Pilih salah satu) |
|----------------|----------------------------------------|
| `192.168.1.1` | `192.168.1.100` - `192.168.1.200` |
| `192.168.0.1` | `192.168.0.100` - `192.168.0.200` |
| `10.0.0.1` | `10.0.0.100` - `10.0.0.200` |
| `10.75.111.1` | `10.75.111.100` - `10.75.111.200` |

📝 **Pilih IP Static:** `_________________`

**⚠️ PENTING:** Pastikan IP belum dipakai device lain!

Test dengan ping:
```cmd
ping 192.168.1.184
```

Jika **"Request timed out"** atau **"Destination host unreachable"** = ✅ **IP tersedia**  
Jika **"Reply from..."** = ❌ **IP sudah dipakai, pilih yang lain**

---

### ✅ **Step 3: Edit & Upload Firmware ESP32**

1. **Buka Arduino IDE**

2. **Buka file:** `esp32_cam_static_ip_mqtt.ino`

3. **Edit 3 tempat ini:**

```cpp
// ===== EDIT #1: WiFi Credentials =====
const char* WIFI_SSID = "WiFi_Rumah_Saya";        // ← GANTI INI
const char* WIFI_PASSWORD = "password123";         // ← GANTI INI
```

```cpp
// ===== EDIT #2: Static IP Configuration =====
IPAddress local_IP(192, 168, 1, 184);      // ← IP dari Step 2
IPAddress gateway(192, 168, 1, 1);         // ← Gateway dari Step 1
```

**Contoh nyata:**

**Jika gateway Anda: `192.168.1.1`**
```cpp
IPAddress local_IP(192, 168, 1, 184);
IPAddress gateway(192, 168, 1, 1);
```

**Jika gateway Anda: `10.75.111.1`**
```cpp
IPAddress local_IP(10, 75, 111, 184);
IPAddress gateway(10, 75, 111, 1);
```

4. **Upload ke ESP32-CAM**

5. **Buka Serial Monitor (115200 baud)**

6. **Cek output:**

```
========================================
🔥 ESP32-CAM FIRE DETECTION
========================================
✅ WiFi connected!
   IP Address: 192.168.1.184    ← IP TETAP INI
   Gateway: 192.168.1.1
========================================
```

7. **Test di browser:**

Buka browser, ketik:
```
http://192.168.1.184
```

Jika muncul halaman ESP32-CAM = ✅ **BERHASIL!**

---

### ✅ **Step 4: Test Python Auto-Discovery**

1. **Jalankan IP Manager:**

```cmd
cd d:\zakaiot
python esp32_ip_manager.py
```

2. **Pilih mode 1** (Wait for IP)

3. **Output yang benar:**

```
📡 ESP32-CAM IP RECEIVED!
📍 IP Address: 192.168.1.184
📹 Stream URL: http://192.168.1.184:81/stream
💾 IP cached
📝 Updating config files...
   ✅ Updated: config_yolov10.json
   ✅ Updated: config_esp32_ultra.json
✅ Done!
```

---

### ✅ **Step 5: Test Fire Detection**

```cmd
python firedetect_mqtt.py
```

Output:
```
🔍 Auto-discovering ESP32-CAM IP...
✅ Auto-discovered: http://192.168.1.184:81/stream
📦 Loading YOLOv10 model...
✅ Model loaded!
🔌 Connecting to ESP32-CAM: http://192.168.1.184:81/stream
✅ Stream connected successfully!
📡 MQTT connected
🎉 Fire detection running!
```

---

## 🎉 **SELESAI!**

Sekarang:
- ✅ IP ESP32 tetap: `192.168.1.184`
- ✅ Python auto-detect via MQTT
- ✅ Tidak perlu edit code lagi
- ✅ Restart ESP32 = IP tetap sama

---

## 🔄 **DAILY USAGE**

Mulai sekarang, **cukup jalankan**:

```cmd
python firedetect_mqtt.py
```

atau

```cmd
run_auto_discovery.bat
```

**Selesai!** Python akan otomatis:
1. Detect IP dari MQTT
2. Update config files
3. Connect ke ESP32-CAM
4. Start fire detection

**Tidak perlu edit code lagi! 🎉**

---

## ⚠️ **TROUBLESHOOTING CEPAT**

### **ESP32 tidak connect WiFi**
```cpp
// Cek:
1. SSID benar? (case-sensitive!)
2. Password benar?
3. WiFi 2.4GHz? (ESP32 tidak support 5GHz)
```

### **IP tidak muncul di Serial Monitor**
```cpp
// Kemungkinan:
1. Gateway salah
2. IP sudah dipakai device lain
3. Restart router
```

### **Python tidak dapat IP**
```cmd
# Cek MQTT broker:
telnet 13.213.57.228 1883

# Jika gagal, cek Serial Monitor ESP32
```

### **Stream tidak bisa dibuka**
```cmd
# Test ping:
ping 192.168.1.184

# Test browser:
http://192.168.1.184

# Cek firewall
```

---

## 📖 **DOKUMENTASI LENGKAP**

Baca: `SOLUTION_IP_PROBLEM.md`

---

**Semoga membantu! 🚀**
