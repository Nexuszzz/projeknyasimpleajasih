# 🔥 SOLUSI IP ESP32-CAM YANG SELALU BERUBAH

## 📋 **MASALAH**
- ESP32-CAM mendapat IP Dynamic dari DHCP router
- Setiap restart/reconnect WiFi, IP berubah
- Harus edit manual file Python setiap kali IP berubah
- Sangat tidak efisien dan membuang waktu

## ✅ **SOLUSI IMPLEMENTASI**

Saya implementasikan **3 solusi powerful**:

### **1. 🔒 Static IP di ESP32-CAM**
- ESP32 menggunakan IP tetap yang tidak berubah
- Konfigurasi di level firmware

### **2. 📡 MQTT IP Broadcasting**
- ESP32 broadcast IP-nya via MQTT setiap 30 detik
- Python subscribe dan auto-update config files
- Tidak perlu manual edit lagi

### **3. 🌐 mDNS Hostname**
- Akses ESP32 via hostname: `esp32cam.local`
- Tidak perlu tahu IP address

---

## 🚀 **CARA PENGGUNAAN**

### **A. Setup ESP32-CAM (Sekali Saja)**

#### **1. Buka Arduino IDE**

#### **2. Upload firmware baru:**
```
File: esp32_cam_static_ip_mqtt.ino
```

#### **3. Edit konfigurasi di firmware:**

```cpp
// WiFi Credentials
const char* WIFI_SSID = "Nama_WiFi_Anda";
const char* WIFI_PASSWORD = "Password_WiFi_Anda";

// Static IP Configuration (PENTING!)
IPAddress local_IP(192, 168, 1, 184);      // IP tetap untuk ESP32-CAM
IPAddress gateway(192, 168, 1, 1);         // Gateway router Anda
IPAddress subnet(255, 255, 255, 0);        // Subnet mask
```

#### **4. Cara tahu Gateway Router Anda:**

**Windows CMD:**
```cmd
ipconfig
```
Cari bagian:
```
Default Gateway . . . . . . . . . : 192.168.1.1
```

**Contoh Network Common:**
- TP-Link/Tenda: `192.168.0.1` atau `192.168.1.1`
- Indihome: `192.168.1.1`
- Kampus/Kantor: `10.x.x.1` (contoh: `10.75.111.1`)

#### **5. Pilih IP Static yang tepat:**
- **Harus 1 subnet** dengan gateway
- Contoh jika gateway `192.168.1.1`:
  - ✅ Bisa: `192.168.1.100` sampai `192.168.1.254`
  - ❌ Jangan: `192.168.0.x` atau `10.x.x.x`
  
- Contoh jika gateway `10.75.111.1`:
  - ✅ Bisa: `10.75.111.100` sampai `10.75.111.254`
  - ❌ Jangan: `192.168.x.x`

#### **6. Upload ke ESP32-CAM**

#### **7. Buka Serial Monitor (115200 baud)**
Akan muncul:
```
========================================
🔥 ESP32-CAM FIRE DETECTION
   Static IP + MQTT Broadcasting
========================================
✅ WiFi connected!
   IP Address: 192.168.1.184
   Gateway: 192.168.1.1
✅ MQTT connected!
📡 IP Broadcast via MQTT:
   IP: 192.168.1.184
   Stream: http://192.168.1.184:81/stream
========================================
🎉 READY!
========================================
📍 Stream URL: http://192.168.1.184:81/stream
📍 Or use: http://esp32cam.local:81/stream
========================================
```

✅ **IP sekarang TETAP: `192.168.1.184`**

---

### **B. Setup Python (Otomatis)**

#### **Metode 1: Auto-Discovery (RECOMMENDED)**

Jalankan fire detection seperti biasa, IP akan otomatis ter-detect:

```cmd
run_auto_discovery.bat
```

Atau:

```cmd
python firedetect_mqtt.py
```

Output:
```
🔍 Auto-discovering ESP32-CAM IP...
📡 ESP32-CAM IP RECEIVED!
📍 IP Address: 192.168.1.184
📹 Stream URL: http://192.168.1.184:81/stream
💾 IP cached: 192.168.1.184
📝 Updating config files...
   ✅ Updated: config_yolov10.json
   ✅ Updated: config_esp32_ultra.json
✅ Auto-discovered: http://192.168.1.184:81/stream
```

#### **Metode 2: Manual IP Manager**

Jika ingin update IP secara manual:

```cmd
run_ip_manager.bat
```

Atau:

```cmd
python esp32_ip_manager.py
```

Pilih mode:
- **Mode 1**: Wait for IP from MQTT (live)
- **Mode 2**: Use cached IP
- **Mode 3**: Test connection

---

## 🎯 **KEUNTUNGAN SOLUSI INI**

### ✅ **Tidak Perlu Edit Code Lagi!**
- ESP32 punya IP static: `192.168.1.184` (tetap)
- Python auto-detect via MQTT
- Config files auto-update

### ✅ **Backup Jika MQTT Gagal**
- IP di-cache di `esp32_ip_cache.json`
- Tetap bisa jalan walau MQTT offline

### ✅ **Multi-method Access**
```python
# Via IP Static
http://192.168.1.184:81/stream

# Via Hostname (jika support mDNS)
http://esp32cam.local:81/stream
```

### ✅ **Auto-Retry Connection**
Jika koneksi gagal, Python otomatis:
1. Coba reconnect
2. Coba auto-discover IP baru
3. Update config files

---

## 📂 **FILE YANG DIBUAT**

### **Arduino (ESP32-CAM):**
```
esp32_cam_static_ip_mqtt.ino     - Firmware dengan Static IP + MQTT
```

### **Python:**
```
esp32_ip_manager.py              - IP Manager (auto-discovery)
run_ip_manager.bat               - Jalankan IP Manager
run_auto_discovery.bat           - Fire detection dengan auto-discovery
esp32_ip_cache.json              - Cache IP (auto-created)
```

### **Modified:**
```
firedetect_mqtt.py               - Updated dengan auto-discovery
```

---

## 🔧 **TROUBLESHOOTING**

### **Problem 1: ESP32 tidak connect ke WiFi**

**Solusi:**
- Pastikan SSID dan password benar (case-sensitive!)
- Pastikan WiFi 2.4GHz (ESP32 tidak support 5GHz)
- Cek signal strength

### **Problem 2: ESP32 tidak dapat IP static**

**Cek Serial Monitor:**
```
❌ Static IP configuration failed!
```

**Solusi:**
- Gateway salah → cek dengan `ipconfig`
- IP sudah dipakai device lain → ganti IP lain
- Restart router

### **Problem 3: Python tidak terima IP via MQTT**

**Solusi:**
```cmd
# Cek MQTT broker
telnet 13.213.57.228 1883
```

Jika gagal:
- MQTT broker down
- Firewall block port 1883
- ESP32 tidak connect ke MQTT (cek Serial Monitor)

### **Problem 4: Cached IP salah**

**Solusi:**
```cmd
# Delete cache
del esp32_ip_cache.json

# Re-discover
python esp32_ip_manager.py
```

---

## 🎓 **PENJELASAN TEKNIS**

### **Static IP vs DHCP**

| Aspect | DHCP (Dynamic) | Static IP |
|--------|----------------|-----------|
| IP Address | Berubah-ubah | Tetap |
| Configuration | Otomatis | Manual |
| Stability | ❌ Low | ✅ High |
| Best for | Laptop, Phone | Server, IoT |

### **Cara Kerja MQTT Broadcasting**

```
ESP32-CAM                        MQTT Broker                    Python
    |                                 |                             |
    | 1. Connect WiFi (Static IP)     |                             |
    |-------------------------------->|                             |
    | 2. Publish IP to topic          |                             |
    |    "lab/zaks/esp32cam/ip"       |                             |
    |-------------------------------->|                             |
    |                                 | 3. Notify subscribers       |
    |                                 |---------------------------->|
    |                                 |                             |
    |                                 | 4. Python receives IP       |
    |                                 |<----------------------------|
    |                                 |                             |
    |                                 | 5. Update config files      |
    |                                 |                             |
    | 6. Python connect to stream     |                             |
    |<------------------------------------------------------------|
```

### **mDNS (Bonus Feature)**

mDNS = Multicast DNS = "Bonjour" protocol

```
http://esp32cam.local ----resolves to-----> 192.168.1.184
```

**Syarat:**
- ESP32 dan PC dalam 1 network
- Windows: Install Bonjour Service
- Linux/Mac: Built-in support

---

## 📊 **SUMMARY**

| Sebelum | Sesudah |
|---------|---------|
| IP berubah: `10.75.111.108` → `10.75.111.150` | IP tetap: `192.168.1.184` |
| Edit manual `config_yolov10.json` | ✅ Auto-update via MQTT |
| Edit manual `firedetect_mqtt.py` | ✅ Auto-discovery |
| Restart program setiap IP berubah | ✅ Auto-retry & reconnect |
| Buang waktu 5-10 menit | ⚡ 0 detik (otomatis) |

---

## 🎉 **KESIMPULAN**

### **Upload Sekali ke ESP32:**
```
esp32_cam_static_ip_mqtt.ino
```

### **Jalankan Python:**
```cmd
python firedetect_mqtt.py
```

### **DONE! ✅**
- IP automatically discovered via MQTT
- Config files automatically updated
- Never edit code again!

---

## 📞 **NEED HELP?**

Jika masih ada masalah:

1. ✅ Cek Serial Monitor ESP32 (115200 baud)
2. ✅ Test ping ESP32: `ping 192.168.1.184`
3. ✅ Test browser: `http://192.168.1.184`
4. ✅ Test MQTT: `telnet 13.213.57.228 1883`

---

**Author:** AI Assistant  
**Date:** November 2025  
**License:** MIT
