# 🔥 ESP32-CAM Fire Detection dengan Gemini AI (Async Optimized)

## 📋 Overview

Sistem deteksi kebakaran real-time menggunakan **ESP32-CAM** yang terhubung via **MQTT**, dengan verifikasi **Gemini AI** yang berjalan secara **asynchronous** (non-blocking) untuk performa optimal.

## ✨ Features

### 🎯 Core Features
- ✅ **Auto-Discovery ESP32-CAM** via MQTT
- ✅ **Async Gemini AI Verification** (non-blocking, smooth FPS)
- ✅ **High Sensitivity Detection** (threshold 0.40)
- ✅ **Multi-Device Support** (multiple ESP32-CAM simultaneously)
- ✅ **Real-time Statistics** (FPS, accuracy, response time)

### 🖼️ Image Processing
- ✅ **CLAHE Enhancement** (better see flames in dark)
- ✅ **Sharpening Filter** (clearer flame edges)
- ✅ **Adaptive Resizing** (performance optimization)

### 🔔 Alert System
- ✅ **MQTT Control Commands** (buzzer, LED, relay)
- ✅ **Automatic Alert Triggering** (when fire verified)
- ✅ **Configurable Alert Duration**

### 📊 Monitoring
- ✅ **Real-time Display** (per-device windows)
- ✅ **Live Statistics** (detections, verification, alerts)
- ✅ **Device Status** (IP, uptime, frame count)
- ✅ **Gemini Performance Metrics** (avg response time, error rate)

---

## 🛠️ Requirements

### Hardware
```
1. ESP32-CAM Module
   - With MQTT firmware installed
   - Connected to WiFi network

2. Computer/Server
   - Windows/Linux/Mac
   - Python 3.8+
   - Internet connection (for Gemini API)
```

### Software Dependencies
```bash
pip install opencv-python
pip install numpy
pip install ultralytics
pip install paho-mqtt
pip install requests
```

### Files Required
```
fire_training/fire_yolov8n_best.pt  # YOLO fire detection model
fire_detect_esp32_gemini_async.py   # Main script
start_esp32_gemini_async.bat        # Launcher (Windows)
```

---

## 🚀 Quick Start

### 1. ESP32-CAM Setup

Upload firmware ESP32-CAM dengan kode berikut:

```cpp
// ESP32-CAM MQTT Fire Detection Client
#include <WiFi.h>
#include <PubSubClient.h>
#include "esp_camera.h"
#include <ArduinoJson.h>

// WiFi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// MQTT Configuration
const char* mqtt_server = "broker.hivemq.com";
const int mqtt_port = 1883;
String device_id = "ESP32CAM_" + String(ESP.getEfuseMac(), HEX);

// MQTT Topics
String topic_discovery = "iot/fire/discovery";
String topic_frame = "iot/fire/camera/" + device_id;
String topic_control = "iot/fire/control/" + device_id;

WiFiClient espClient;
PubSubClient mqtt_client(espClient);

// Camera pins (AI-THINKER)
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

// Control pins
#define BUZZER_PIN 12
#define LED_PIN    33
#define RELAY_PIN  13

void setup() {
  Serial.begin(115200);
  
  // Initialize control pins
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_PIN, LOW);
  digitalWrite(RELAY_PIN, LOW);
  
  // Connect WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected: " + WiFi.localIP().toString());
  
  // Initialize camera
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sscb_sda = SIOD_GPIO_NUM;
  config.pin_sscb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  
  if(psramFound()){
    config.frame_size = FRAMESIZE_VGA;  // 640x480
    config.jpeg_quality = 12;
    config.fb_count = 2;
  } else {
    config.frame_size = FRAMESIZE_SVGA;
    config.jpeg_quality = 12;
    config.fb_count = 1;
  }
  
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed: 0x%x\n", err);
    return;
  }
  Serial.println("Camera initialized!");
  
  // Setup MQTT
  mqtt_client.setServer(mqtt_server, mqtt_port);
  mqtt_client.setCallback(mqtt_callback);
  mqtt_client.setBufferSize(32768);  // 32KB buffer for images
}

void mqtt_callback(char* topic, byte* payload, unsigned int length) {
  String topicStr = String(topic);
  
  if (topicStr == topic_discovery) {
    // Respond to discovery request
    announce_device();
  }
  else if (topicStr == topic_control) {
    // Handle control commands
    DynamicJsonDocument doc(256);
    deserializeJson(doc, payload, length);
    
    String command = doc["command"];
    String value = doc["value"];
    
    if (command == "buzzer") {
      digitalWrite(BUZZER_PIN, value == "on" ? HIGH : LOW);
    }
    else if (command == "led") {
      if (value == "blink") {
        for(int i=0; i<3; i++) {
          digitalWrite(LED_PIN, HIGH);
          delay(200);
          digitalWrite(LED_PIN, LOW);
          delay(200);
        }
      } else {
        digitalWrite(LED_PIN, value == "on" ? HIGH : LOW);
      }
    }
    else if (command == "relay") {
      digitalWrite(RELAY_PIN, value == "on" ? HIGH : LOW);
    }
  }
}

void announce_device() {
  DynamicJsonDocument doc(256);
  doc["action"] = "device_announce";
  doc["device_id"] = device_id;
  doc["ip"] = WiFi.localIP().toString();
  doc["model"] = "ESP32-CAM";
  doc["timestamp"] = millis();
  
  String output;
  serializeJson(doc, output);
  mqtt_client.publish(topic_discovery.c_str(), output.c_str());
  Serial.println("Device announced");
}

void reconnect_mqtt() {
  while (!mqtt_client.connected()) {
    Serial.print("Connecting to MQTT...");
    if (mqtt_client.connect(device_id.c_str())) {
      Serial.println("connected!");
      mqtt_client.subscribe(topic_discovery.c_str());
      mqtt_client.subscribe(topic_control.c_str());
      announce_device();
    } else {
      Serial.print("failed, rc=");
      Serial.println(mqtt_client.state());
      delay(5000);
    }
  }
}

void loop() {
  if (!mqtt_client.connected()) {
    reconnect_mqtt();
  }
  mqtt_client.loop();
  
  // Capture and send frame
  camera_fb_t * fb = esp_camera_fb_get();
  if (fb) {
    mqtt_client.publish(topic_frame.c_str(), fb->buf, fb->len);
    esp_camera_fb_return(fb);
  }
  
  delay(100);  // 10 FPS
}
```

### 2. Run Detection System

**Windows:**
```bash
start_esp32_gemini_async.bat
```

**Linux/Mac:**
```bash
python fire_detect_esp32_gemini_async.py
```

---

## 📊 System Architecture

```
┌─────────────────┐
│   ESP32-CAM #1  │──┐
└─────────────────┘  │
                     │
┌─────────────────┐  │    ┌──────────────────┐
│   ESP32-CAM #2  │──┼────│  MQTT Broker     │
└─────────────────┘  │    │ (HiveMQ/Mosquitto│
                     │    └──────────────────┘
┌─────────────────┐  │              │
│   ESP32-CAM #N  │──┘              │
└─────────────────┘                 │
                                    │
                    ┌───────────────┴────────────────┐
                    │                                │
                    │  Fire Detection System         │
                    │  (Python Script)               │
                    │                                │
                    │  ┌──────────────────────────┐  │
                    │  │  YOLO Detection          │  │
                    │  │  (YOLOv8 Model)          │  │
                    │  └──────────┬───────────────┘  │
                    │             │                  │
                    │             ▼                  │
                    │  ┌──────────────────────────┐  │
                    │  │  Image Enhancement       │  │
                    │  │  - CLAHE                 │  │
                    │  │  - Sharpening            │  │
                    │  └──────────┬───────────────┘  │
                    │             │                  │
                    │             ▼                  │
                    │  ┌──────────────────────────┐  │
                    │  │  Gemini AI Verifier      │  │
                    │  │  (Async Worker Thread)   │  │
                    │  └──────────┬───────────────┘  │
                    │             │                  │
                    └─────────────┼──────────────────┘
                                  │
                                  ▼
                        ┌─────────────────┐
                        │  Gemini 2.0 API │
                        │  (REST API)     │
                        └─────────────────┘
```

---

## 🔧 Configuration

### MQTT Settings
```python
MQTT_BROKER = "broker.hivemq.com"  # Change to your broker
MQTT_PORT = 1883
MQTT_KEEPALIVE = 60
```

### Detection Parameters
```python
CONF_THRESHOLD = 0.20          # YOLO confidence (lower = more sensitive)
MIN_AREA = 100                 # Minimum detection area in pixels
GEMINI_COOLDOWN = 1.5          # Seconds between Gemini calls
GEMINI_SCORE_THRESHOLD = 0.40  # Gemini verification threshold
```

### Alert Configuration
```python
BUZZER_DURATION = 2.0   # Seconds
RELAY_DURATION = 5.0    # Seconds
LED_BLINK_COUNT = 3     # Times
```

### Gemini API
```python
GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_API_KEY = "YOUR_API_KEY"  # Set via environment variable or hardcode
```

---

## 📡 MQTT Topics

### Discovery
```
Topic: iot/fire/discovery
Direction: Bidirectional

Request (from server):
{
  "action": "request_devices",
  "timestamp": 1234567890.123
}

Response (from ESP32):
{
  "action": "device_announce",
  "device_id": "ESP32CAM_1A2B3C4D",
  "ip": "192.168.1.100",
  "model": "ESP32-CAM",
  "timestamp": 1234567890
}
```

### Frame Stream
```
Topic: iot/fire/camera/{device_id}
Direction: ESP32 → Server
Payload: JPEG image (binary)
```

### Control Commands
```
Topic: iot/fire/control/{device_id}
Direction: Server → ESP32

Buzzer Control:
{
  "command": "buzzer",
  "value": "on"/"off",
  "timestamp": 1234567890.123
}

LED Control:
{
  "command": "led",
  "value": "on"/"off"/"blink",
  "timestamp": 1234567890.123
}

Relay Control:
{
  "command": "relay",
  "value": "on"/"off",
  "timestamp": 1234567890.123
}
```

---

## 🎯 Detection Flow

```
1. ESP32-CAM captures frame
2. Frame sent via MQTT
3. Python script receives frame
4. YOLO detection (confidence ≥ 0.20)
   │
   ├─ No detection → Continue
   │
   └─ Detection found
      │
      ├─ Check area (≥ 100 pixels)
      │
      ├─ Image enhancement (CLAHE + Sharpen)
      │
      ├─ Submit to Gemini (async, non-blocking)
      │
      └─ Gemini Response
         │
         ├─ is_fire=true, score≥0.40
         │  │
         │  ├─ ✅ VERIFIED FIRE
         │  ├─ Display green box
         │  └─ Send MQTT alert (buzzer, LED)
         │
         └─ is_fire=false OR score<0.40
            │
            └─ ❌ REJECTED (hide detection)
```

---

## 📊 Performance Metrics

### Expected Performance
```
FPS: 15-25 (depending on network and Gemini response time)
Gemini Response Time: 2-5 seconds
Detection Latency: <100ms (YOLO only)
Total Latency: 2-5 seconds (with Gemini verification)
```

### Resource Usage
```
CPU: 30-50% (1 device)
RAM: 500-800 MB
Network: ~50-100 KB/s per device (10 FPS at 640x480)
```

---

## 🐛 Troubleshooting

### No Devices Found
```
Problem: "❌ No ESP32-CAM devices found!"

Solutions:
1. Check ESP32-CAM is powered and running
2. Verify WiFi connection on ESP32
3. Check MQTT broker is accessible
4. Verify topic names match (case-sensitive)
5. Try different MQTT broker (e.g., test.mosquitto.org)
```

### Low FPS / Freeze
```
Problem: FPS drops or video freezes

Solutions:
1. Reduce GEMINI_COOLDOWN (e.g., 2.0 → 1.5)
2. Increase frame skip on ESP32 (delay 100 → 200)
3. Lower camera resolution (VGA → QVGA)
4. Check network latency
5. Ensure Gemini API is responding fast
```

### Gemini Not Detecting Fire
```
Problem: Real fire not detected by Gemini

Solutions:
1. Lower GEMINI_SCORE_THRESHOLD (0.40 → 0.30)
2. Check image quality (increase JPEG quality)
3. Ensure proper lighting (not too dark/bright)
4. Verify API key is valid
5. Check Gemini response in console
```

### False Positives
```
Problem: Too many false alarms

Solutions:
1. Increase CONF_THRESHOLD (0.20 → 0.25)
2. Increase GEMINI_SCORE_THRESHOLD (0.40 → 0.50)
3. Increase MIN_AREA (100 → 150)
4. Retrain YOLO model with more data
```

---

## 🔐 Security Considerations

### MQTT Security
```python
# Use authentication
client.username_pw_set("username", "password")

# Use TLS/SSL
client.tls_set(ca_certs="ca.crt", 
               certfile="client.crt",
               keyfile="client.key")
```

### API Key Protection
```bash
# Set environment variable
export GOOGLE_API_KEY="your_api_key_here"

# Or use .env file
pip install python-dotenv
```

```python
from dotenv import load_dotenv
load_dotenv()
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY")
```

---

## 📈 Advanced Usage

### Multi-Broker Support
```python
# Add multiple MQTT brokers
brokers = [
    {"host": "broker.hivemq.com", "port": 1883},
    {"host": "test.mosquitto.org", "port": 1883},
    {"host": "192.168.1.50", "port": 1883}  # Local broker
]
```

### Custom Alert Logic
```python
def _send_alert(self, device_id, result):
    score = result["score"]
    
    if score >= 0.90:
        # High confidence - immediate action
        self.esp32_manager.send_control(device_id, "buzzer", "on")
        self.esp32_manager.send_control(device_id, "relay", "on")
        # Send to emergency services
        
    elif score >= 0.70:
        # Medium confidence - warning
        self.esp32_manager.send_control(device_id, "led", "blink")
        # Send notification
        
    else:
        # Low confidence - log only
        pass
```

### Database Logging
```python
import sqlite3

# Store detections
conn = sqlite3.connect("fire_detections.db")
cursor = conn.cursor()

cursor.execute("""
    INSERT INTO detections 
    (timestamp, device_id, yolo_conf, gemini_score, is_verified)
    VALUES (?, ?, ?, ?, ?)
""", (time.time(), device_id, yolo_conf, gemini_score, is_verified))

conn.commit()
```

---

## 📝 License

MIT License - Feel free to use and modify

---

## 👨‍💻 Author

Fire Detection System with ESP32-CAM and Gemini AI
Version: 1.0.0 (Async Optimized)
Date: 2025

---

## 🎓 References

- [YOLOv8 Documentation](https://docs.ultralytics.com/)
- [Gemini API Documentation](https://ai.google.dev/docs)
- [ESP32-CAM Documentation](https://github.com/espressif/arduino-esp32)
- [Paho MQTT Python](https://www.eclipse.org/paho/index.php?page=clients/python/index.php)

---

**Happy Detecting! 🔥🚨**
