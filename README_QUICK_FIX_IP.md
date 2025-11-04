# ⚡ QUICK FIX - IP HARDCODED PROBLEM

## 🔴 Problem
ESP32-CAM IP berubah setelah upload firmware, tapi Python masih pakai IP lama!

## ✅ Solution (3 Steps)

### Step 1: Update IP
```cmd
update_ip_first.bat
```
Wait 10-40 detik sampai IP diterima.

### Step 2: Verify
Cek output harus ada:
```
✅ Updated: config_yolov10.json
✅ Updated: config_esp32_ultra.json  
✅ Updated: config_esp32_gemini.json
```

### Step 3: Run Detection
```cmd
python firedetect_mqtt.py
```
Atau:
```cmd
python fire_esp32_mqtt_ultra.py
```

---

## 📋 Troubleshooting

### Error: "Timeout waiting for IP"
**Fix:**
1. Cek Serial Monitor ESP32: harus ada "[MQTT] ✅ Connected!"
2. Pastikan PC connect ke hotspot RedmiNote13 yang sama
3. Restart ESP32-CAM (reset button)
4. Ulangi step 1

### Error: "Stream connection error"
**Fix:**
```cmd
del esp32_ip_cache.json
update_ip_first.bat
python firedetect_mqtt.py
```

### Config tidak update
**Manual fix:**
1. Buka `config_yolov10.json`
2. Edit: `"esp32_cam_url": "http://192.168.43.XXX:81/stream"`
3. Ganti XXX dengan IP dari Serial Monitor
4. Save
5. Ulangi untuk `config_esp32_ultra.json` & `config_esp32_gemini.json`

---

## 📖 Full Documentation
- **Troubleshooting lengkap:** `TROUBLESHOOT_IP_HARDCODED.md`
- **Technical summary:** `SUMMARY_FIX_IP_HARDCODED.md`
- **Hotspot setup:** `HOTSPOT_HP_SOLUTION.md`

---

## ✅ Success Indicators
Program OK jika muncul:
```
📡 ESP32-CAM IP RECEIVED!
📍 IP Address: 192.168.43.XXX
✅ Stream connected successfully!
```

**Good luck! 🔥**
