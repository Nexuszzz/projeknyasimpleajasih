# 🎨 VISUAL GUIDE - SOLUSI IP ESP32-CAM

## 📊 **PERBANDINGAN: SEBELUM vs SESUDAH**

### **❌ SEBELUM (Masalah):**

```
┌─────────────────────────────────────────────────────────┐
│  SKENARIO: ESP32 Restart atau Router Restart           │
└─────────────────────────────────────────────────────────┘

Step 1: ESP32 restart
   ├─ WiFi reconnect
   └─ DHCP assign IP: 10.75.111.108 → 10.75.111.150 ❌ BERUBAH!

Step 2: Python run firedetect_mqtt.py
   ├─ Read config: "http://10.75.111.108:81/stream"
   ├─ Try connect...
   └─ ❌ CONNECTION FAILED! (IP sudah berubah)

Step 3: Manual Fix
   ├─ Cek Serial Monitor ESP32 → lihat IP baru
   ├─ Edit config_yolov10.json → ganti IP manual
   ├─ Edit firedetect_mqtt.py → ganti IP manual (jika hardcoded)
   ├─ Save files
   └─ Re-run Python script

⏱️  Time wasted: 5-10 menit
😫 Frustration: HIGH
🔄 Repeat: Setiap kali IP berubah
```

---

### **✅ SESUDAH (Solusi):**

```
┌─────────────────────────────────────────────────────────┐
│  SKENARIO: ESP32 Restart atau Router Restart           │
└─────────────────────────────────────────────────────────┘

Step 1: ESP32 restart
   ├─ WiFi reconnect
   ├─ Static IP configured: 192.168.1.184 ✅ TETAP!
   ├─ Connect MQTT broker
   └─ Broadcast IP via MQTT: "lab/zaks/esp32cam/ip"

Step 2: Python run firedetect_mqtt.py
   ├─ Auto-discover IP from MQTT
   ├─ Receive: "http://192.168.1.184:81/stream"
   ├─ Update all config files automatically
   ├─ Cache IP to esp32_ip_cache.json
   ├─ Connect to stream
   └─ ✅ START DETECTION!

⏱️  Time wasted: 0 detik (otomatis)
😊 Frustration: ZERO
🔄 Repeat: Tidak perlu! (automatic)
```

---

## 🏗️ **ARCHITECTURE DIAGRAM**

```
┌────────────────────────────────────────────────────────────────┐
│                     COMPLETE SYSTEM                            │
└────────────────────────────────────────────────────────────────┘

                    ┌─────────────────┐
                    │   ESP32-CAM     │
                    │                 │
                    │ Features:       │
                    │ • Static IP     │
                    │ • MQTT Client   │
                    │ • Web Server    │
                    │ • Camera Stream │
                    │ • mDNS Hostname │
                    └────────┬────────┘
                             │
                ┌────────────┼────────────┐
                │                         │
                ▼                         ▼
        ┌──────────────┐          ┌─────────────┐
        │ MQTT Broker  │          │   Router    │
        │              │          │             │
        │ Broker:      │          │ Gateway:    │
        │13.213.57.228 │          │192.168.1.1  │
        │              │          │             │
        │ Topics:      │          │ DHCP: OFF   │
        │ • ../ip      │          │ (for ESP32) │
        │ • ../alert   │          └─────────────┘
        │ • ../event   │
        └──────┬───────┘
               │
               │ Subscribe & Receive
               │
               ▼
    ┌─────────────────────────────┐
    │    Python Environment       │
    │                             │
    │  ┌───────────────────────┐  │
    │  │ esp32_ip_manager.py   │  │
    │  │                       │  │
    │  │ • Subscribe MQTT      │  │
    │  │ • Parse IP            │  │
    │  │ • Update configs      │  │
    │  │ • Cache to JSON       │  │
    │  └───────────────────────┘  │
    │            │                │
    │            ▼                │
    │  ┌───────────────────────┐  │
    │  │ Config Files:         │  │
    │  │ • config_yolov10.json │  │
    │  │ • config_esp32_ultra  │  │
    │  │ • config_esp32_gemini │  │
    │  └───────────────────────┘  │
    │            │                │
    │            ▼                │
    │  ┌───────────────────────┐  │
    │  │ firedetect_mqtt.py    │  │
    │  │                       │  │
    │  │ • Load config         │  │
    │  │ • Connect stream      │  │
    │  │ • Fire detection      │  │
    │  │ • MQTT alerts         │  │
    │  └───────────────────────┘  │
    └─────────────────────────────┘
               │
               │ HTTP GET
               │
               ▼
    http://192.168.1.184:81/stream
               │
               ▼
        ┌──────────────┐
        │ MJPEG Stream │
        │   (Video)    │
        └──────────────┘
```

---

## 🔄 **DATA FLOW DIAGRAM**

### **1. ESP32 Startup & IP Announcement:**

```
ESP32-CAM                    MQTT Broker                Python
    │                            │                          │
    │ 1. Power ON                │                          │
    │ 2. Connect WiFi            │                          │
    │    (Static IP)             │                          │
    │ 3. IP = 192.168.1.184      │                          │
    │                            │                          │
    │ 4. Connect MQTT            │                          │
    ├───────────────────────────>│                          │
    │   (Connected)              │                          │
    │                            │                          │
    │ 5. Publish IP              │                          │
    ├───────────────────────────>│                          │
    │   Topic: lab/zaks/esp32cam/ip                        │
    │   Payload: {               │                          │
    │     "ip": "192.168.1.184", │                          │
    │     "stream_url": "http://...81/stream"              │
    │   }                        │                          │
    │   (Retained message)       │                          │
    │                            │                          │
```

### **2. Python Auto-Discovery:**

```
Python                      MQTT Broker                ESP32-CAM
    │                            │                          │
    │ 1. Start firedetect_mqtt.py                          │
    │                            │                          │
    │ 2. Init IP Manager         │                          │
    │ 3. Connect MQTT            │                          │
    ├───────────────────────────>│                          │
    │   (Connected)              │                          │
    │                            │                          │
    │ 4. Subscribe topic         │                          │
    ├───────────────────────────>│                          │
    │   "lab/zaks/esp32cam/ip"   │                          │
    │                            │                          │
    │ 5. Receive retained msg    │                          │
    │<───────────────────────────┤                          │
    │   {                        │                          │
    │     "ip": "192.168.1.184"  │                          │
    │   }                        │                          │
    │                            │                          │
    │ 6. Parse IP                │                          │
    │ 7. Update config files     │                          │
    │ 8. Cache to JSON           │                          │
    │                            │                          │
    │ 9. Connect HTTP stream     │                          │
    ├────────────────────────────┼─────────────────────────>│
    │   GET http://192.168.1.184:81/stream                 │
    │                            │                          │
    │ 10. Receive MJPEG stream   │                          │
    │<────────────────────────────┼──────────────────────────┤
    │                            │                          │
    │ 11. Start fire detection   │                          │
    │     (YOLOv8/YOLOv10)       │                          │
    │                            │                          │
```

### **3. Fire Detection & Alert:**

```
Python                      MQTT Broker           ESP32 DevKit (Subscriber)
    │                            │                          │
    │ Fire detected!             │                          │
    │ Confidence: 0.85           │                          │
    │                            │                          │
    │ Publish alert              │                          │
    ├───────────────────────────>│                          │
    │   Topic: lab/zaks/alert    │                          │
    │   Payload: {               │                          │
    │     "alert": "flame_detected",                        │
    │     "conf": 0.85,          │                          │
    │     "bbox": [x,y,w,h]      │                          │
    │   }                        │                          │
    │                            │                          │
    │                            │ Forward to subscriber    │
    │                            ├─────────────────────────>│
    │                            │                          │
    │                            │           ┌──────────────┤
    │                            │           │ Buzzer ON    │
    │                            │           │ LED ON       │
    │                            │           │ Relay ON     │
    │                            │           └──────────────┤
```

---

## 🗺️ **NETWORK TOPOLOGY**

```
                    ┌─────────────────┐
                    │  Internet       │
                    │  (Optional)     │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  WiFi Router    │
                    │  192.168.1.1    │
                    │  (Gateway)      │
                    └────────┬────────┘
                             │
                ┌────────────┼────────────────┐
                │            │                │
        ┌───────▼──────┐ ┌──▼──────────┐ ┌──▼──────────┐
        │  ESP32-CAM   │ │   Laptop    │ │  MQTT       │
        │              │ │  (Python)   │ │  Broker     │
        │ Static IP:   │ │             │ │  (Cloud)    │
        │192.168.1.184 │ │ DHCP/Static │ │13.213.57.228│
        │              │ │             │ │             │
        │ • Camera     │ │ • IP Mgr    │ │ • Port 1883 │
        │ • MQTT Pub   │ │ • Fire Det  │ │ • TLS 8883  │
        │ • HTTP       │ │ • MQTT Sub  │ │             │
        └──────────────┘ └─────────────┘ └─────────────┘
               │                  │              │
               └─────────┬────────┴──────────────┘
                         │
                    LAN Network
                 192.168.1.0/24
```

---

## 📱 **USER INTERFACE MOCKUP**

### **ESP32 Web Interface (http://192.168.1.184):**

```
┌─────────────────────────────────────────────────────┐
│  🔥 ESP32-CAM Fire Detection                        │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ✅ Status: Online                                  │
│                                                     │
│  📍 Network Information:                            │
│     IP Address: 192.168.1.184                       │
│     Hostname: esp32cam.local                        │
│     Signal: -45 dBm (Excellent)                     │
│     Uptime: 1234 seconds                            │
│                                                     │
│  📹 Camera Access:                                  │
│     [📸 Take Snapshot]                              │
│     [🎥 Open Live Stream]                           │
│                                                     │
│  ⚙️  Configuration:                                 │
│     Python Config:                                  │
│     "esp32_cam_url": "http://192.168.1.184:81/stream"│
│                                                     │
│  🔗 Quick Links:                                    │
│     [📊 Status JSON]                                │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### **Python IP Manager CLI:**

```
┌─────────────────────────────────────────────────────┐
│  📡 ESP32-CAM IP MANAGER                            │
├─────────────────────────────────────────────────────┤
│                                                     │
│  📦 Cached IP found: 192.168.1.184                  │
│     Last seen: 2025-11-01 10:30:45                  │
│                                                     │
│  MODES:                                             │
│    1. Wait for new IP from ESP32-CAM (MQTT)         │
│    2. Use cached IP                                 │
│    3. Test connection                               │
│                                                     │
│  Select mode (1/2/3) or 'q' to quit: 1_             │
│                                                     │
└─────────────────────────────────────────────────────┘

  ↓ User selects mode 1 ↓

┌─────────────────────────────────────────────────────┐
│  ⏳ Waiting for ESP32-CAM IP announcement...        │
│                                                     │
│  ✅ MQTT connected: 13.213.57.228:1883              │
│  📡 Subscribed to: lab/zaks/esp32cam/ip             │
│                                                     │
│  ════════════════════════════════════════════════   │
│  📡 ESP32-CAM IP RECEIVED!                          │
│  ════════════════════════════════════════════════   │
│  📍 IP Address: 192.168.1.184                       │
│  📹 Stream URL: http://192.168.1.184:81/stream      │
│  🌐 Hostname: esp32cam.local                        │
│  📶 Signal: -45 dBm                                 │
│  ════════════════════════════════════════════════   │
│                                                     │
│  💾 IP cached: 192.168.1.184                        │
│                                                     │
│  📝 Updating config files...                        │
│     ✅ Updated: config_yolov10.json                 │
│        Old: http://10.75.111.108:81/stream          │
│        New: http://192.168.1.184:81/stream          │
│     ✅ Updated: config_esp32_ultra.json             │
│        Old: http://192.168.1.100:81/stream          │
│        New: http://192.168.1.184:81/stream          │
│                                                     │
│  ✅ Config files updated!                           │
│                                                     │
│  🎉 IP successfully received and configs updated!   │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 📊 **TIMING DIAGRAM**

```
Time    ESP32-CAM              MQTT Broker           Python
0s      Power ON               │                     │
        │                      │                     │
1s      WiFi connecting...     │                     │
        │                      │                     │
3s      WiFi connected ✅      │                     │
        IP: 192.168.1.184      │                     │
        │                      │                     │
4s      MQTT connecting...     │                     │
        │                      │                     │
5s      MQTT connected ✅      │                     │
        ├─────publish IP──────>│                     │
        │                      │                     │
10s     │                      │         Python starts
        │                      │         ├─connect MQTT
        │                      │         │
11s     │                      │<────subscribe────┤
        │                      │                  │
12s     │                      ├───retained msg──>│
        │                      │                  │
        │                      │         Received IP! ✅
        │                      │         Update configs
        │                      │         Cache IP
        │                      │         │
15s     │<──────────────HTTP GET stream──────────┤
        │                      │                  │
        ├─────────MJPEG stream──────────────────>│
        │                      │                  │
        │                      │         Detection start ✅
        │                      │                  │
35s     ├─────periodic IP──────>│                 │
        │  (every 30s)         │                  │
        │                      │                  │
45s     │                      │         Fire detected!
        │                      │<────alert────────┤
        │                      │                  │

Total time to detection: ~15 seconds
```

---

## 🎯 **DECISION TREE**

```
                    START
                      │
                      ▼
          ┌───────────────────────┐
          │ ESP32-CAM powered ON? │
          └───────┬───────────────┘
                  │
         YES ◄────┴────► NO → Turn ON ESP32
                  │
                  ▼
          ┌───────────────────────┐
          │ Static IP configured? │
          └───────┬───────────────┘
                  │
         YES ◄────┴────► NO → Upload new firmware
                  │              (esp32_cam_static_ip_mqtt.ino)
                  ▼
          ┌───────────────────────┐
          │   WiFi connected?     │
          └───────┬───────────────┘
                  │
         YES ◄────┴────► NO → Check SSID/password
                  │              Check signal strength
                  ▼
          ┌───────────────────────┐
          │   MQTT connected?     │
          └───────┬───────────────┘
                  │
         YES ◄────┴────► NO → Check broker address
                  │              Check firewall
                  ▼
          ┌───────────────────────┐
          │ IP broadcasted?       │
          └───────┬───────────────┘
                  │
         YES ◄────┴────► NO → Wait 30s for next broadcast
                  │
                  ▼
          ┌───────────────────────┐
          │ Run Python script     │
          └───────┬───────────────┘
                  │
                  ▼
          ┌───────────────────────┐
          │ IP received from MQTT?│
          └───────┬───────────────┘
                  │
         YES ◄────┴────► NO → Use cached IP
                  │              (esp32_ip_cache.json)
                  ▼
          ┌───────────────────────┐
          │ Configs updated?      │
          └───────┬───────────────┘
                  │
         YES ◄────┴────► NO → Manual update
                  │
                  ▼
          ┌───────────────────────┐
          │ Stream connected?     │
          └───────┬───────────────┘
                  │
         YES ◄────┴────► NO → Check IP/firewall
                  │              Retry connection
                  ▼
          ┌───────────────────────┐
          │ ✅ FIRE DETECTION     │
          │    RUNNING!           │
          └───────────────────────┘
```

---

## 🎨 **COLOR CODING**

```
Status Colors:
  🟢 Green  = Success / Online / Running
  🟡 Yellow = Warning / Waiting / Processing
  🔴 Red    = Error / Offline / Failed
  🔵 Blue   = Information / Note

Component Colors:
  📷 Camera   = Purple
  📡 Network  = Blue
  🔥 Fire     = Orange/Red
  ⚙️  Config   = Gray
  🐍 Python   = Yellow
  📱 Hardware = Green
```

---

## 📈 **STATE DIAGRAM**

```
┌─────────────────────────────────────────────────────┐
│               ESP32-CAM STATES                      │
└─────────────────────────────────────────────────────┘

    [OFF] ──power on──> [BOOTING]
                            │
                            ▼
                        [WIFI_INIT]
                            │
                   ┌────────┴────────┐
                   │                 │
              connected          failed
                   │                 │
                   ▼                 ▼
              [WIFI_OK]    [WIFI_RETRY] ─3x fail─> [ERROR]
                   │                 │
                   │            ┌────┘
                   │            │
                   ▼            ▼
              [MQTT_INIT]   [RESTART]
                   │
           ┌───────┴───────┐
           │               │
      connected        failed
           │               │
           ▼               ▼
      [MQTT_OK]   [MQTT_RETRY] ─3x fail─> [CONTINUE_NO_MQTT]
           │                                      │
           │ broadcast IP                        │
           │                                      │
           ▼                                      ▼
      [STREAMING] <───────────────────────> [STREAMING]
           │                                      │
           │ periodic broadcast (30s)             │
           │                                      │
           └──────────────┬───────────────────────┘
                          │
                   maintain state
                          │
                          ▼
                     [RUNNING] ═══ infinite loop
```

```
┌─────────────────────────────────────────────────────┐
│               PYTHON STATES                         │
└─────────────────────────────────────────────────────┘

    [IDLE] ──run script──> [INIT]
                              │
                              ▼
                      [AUTO_DISCOVER?]
                              │
                     ┌────────┴────────┐
                     │                 │
                   YES                NO
                     │                 │
                     ▼                 ▼
              [MQTT_CONNECT]    [LOAD_CONFIG]
                     │                 │
              ┌──────┴────────┐        │
              │               │        │
         connected        failed       │
              │               │        │
              ▼               ▼        │
         [WAIT_IP]    [USE_CACHE]     │
              │               │        │
         received          │           │
              │               │        │
              └───────┬───────┘        │
                      │                │
                      ▼                ▼
              [UPDATE_CONFIGS] <───────┘
                      │
                      ▼
              [STREAM_CONNECT]
                      │
              ┌───────┴────────┐
              │                │
         success           failed
              │                │
              ▼                ▼
         [DETECTING]      [RETRY] ─3x fail─> [ERROR]
              │                │
              │                └──discover new IP──┐
              │                                     │
              └─────────────────<───────────────────┘
              │
         fire detected
              │
              ▼
         [ALERT] ──publish MQTT──> [DETECTING]
```

---

## 🎓 **EDUCATIONAL DIAGRAMS**

### **Static IP vs DHCP:**

```
┌─────────────────────────────────────────────────────┐
│  DHCP (Dynamic Host Configuration Protocol)         │
└─────────────────────────────────────────────────────┘

Device                Router (DHCP Server)
  │                         │
  ├──DHCP Discover─────────>│
  │                         │ Check available IPs
  │<─────DHCP Offer─────────┤ Offer: 192.168.1.108
  │                         │
  ├──DHCP Request──────────>│
  │                         │ Assign & lease for 24h
  │<─────DHCP ACK───────────┤
  │                         │
  │ IP: 192.168.1.108       │
  │ Valid until: +24h       │
  │                         │
  │ After 24h or restart... │
  │                         │
  ├──DHCP Discover─────────>│
  │                         │ Check available IPs
  │<─────DHCP Offer─────────┤ Offer: 192.168.1.150 ❌ BERUBAH!
  │                         │

❌ Problem: IP tidak konsisten
```

```
┌─────────────────────────────────────────────────────┐
│  Static IP Configuration                            │
└─────────────────────────────────────────────────────┘

Device                Router
  │                    │
  │ Manual config:     │
  │ IP: 192.168.1.184  │
  │ Gateway: ...1.1    │
  │ Subnet: 255.255... │
  │                    │
  ├──ARP Request──────>│ Who has 192.168.1.184?
  │<─────ARP Reply─────┤ Nobody (IP available)
  │                    │
  │ Use 192.168.1.184  │
  │ Permanently! ✅    │
  │                    │
  │ After restart...   │
  │                    │
  │ Still: 192.168.1.184 ✅
  │                    │

✅ Solution: IP konsisten & tetap
```

---

**Selamat belajar! 🚀**
