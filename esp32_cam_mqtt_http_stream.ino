/*
 * ESP32-CAM Fire Detection dengan MQTT + HTTP Stream
 * Compatible dengan fire_detect_esp32_gemini_async.py
 * 
 * Features:
 * - HTTP streaming server (port 81)
 * - MQTT IP broadcast setiap 30 detik
 * - MQTT control (buzzer, LED, relay)
 * - Auto-reconnect WiFi dan MQTT
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include "esp_camera.h"
#include "esp_http_server.h"
#include <ArduinoJson.h>

// ============================================================================
// CONFIGURATION - UBAH SESUAI KEBUTUHAN
// ============================================================================

// WiFi Credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// MQTT Configuration
const char* mqtt_server = "broker.hivemq.com";
const int mqtt_port = 1883;

// Device ID (unique per ESP32)
String device_id = "ESP32CAM_" + String((uint32_t)ESP.getEfuseMac(), HEX);

// MQTT Topics
String topic_ip_broadcast = "iot/fire/esp32/ip";
String topic_control = "iot/fire/control/" + device_id;

// Timing
const unsigned long IP_BROADCAST_INTERVAL = 30000;  // 30 seconds
unsigned long last_broadcast = 0;

// ============================================================================
// HARDWARE PINS
// ============================================================================

// Camera pins (AI-THINKER ESP32-CAM)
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
#define BUZZER_PIN  12
#define LED_PIN     33
#define RELAY_PIN   13

// ============================================================================
// GLOBAL OBJECTS
// ============================================================================

WiFiClient espClient;
PubSubClient mqtt_client(espClient);
httpd_handle_t camera_httpd = NULL;

// ============================================================================
// CAMERA INITIALIZATION
// ============================================================================

bool init_camera() {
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
  
  // Frame size and quality
  if(psramFound()) {
    config.frame_size = FRAMESIZE_VGA;  // 640x480
    config.jpeg_quality = 12;
    config.fb_count = 2;
  } else {
    config.frame_size = FRAMESIZE_SVGA;
    config.jpeg_quality = 12;
    config.fb_count = 1;
  }
  
  // Initialize camera
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("[CAM] ❌ Init failed: 0x%x\n", err);
    return false;
  }
  
  // Camera settings
  sensor_t * s = esp_camera_sensor_get();
  s->set_brightness(s, 0);     // -2 to 2
  s->set_contrast(s, 0);       // -2 to 2
  s->set_saturation(s, 0);     // -2 to 2
  s->set_hmirror(s, 0);        // 0 = disable, 1 = enable
  s->set_vflip(s, 0);          // 0 = disable, 1 = enable
  
  Serial.println("[CAM] ✅ Camera initialized!");
  return true;
}

// ============================================================================
// HTTP STREAM HANDLER
// ============================================================================

#define PART_BOUNDARY "123456789000000000000987654321"
static const char* _STREAM_CONTENT_TYPE = "multipart/x-mixed-replace;boundary=" PART_BOUNDARY;
static const char* _STREAM_BOUNDARY = "\r\n--" PART_BOUNDARY "\r\n";
static const char* _STREAM_PART = "Content-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n";

esp_err_t stream_handler(httpd_req_t *req) {
  camera_fb_t * fb = NULL;
  esp_err_t res = ESP_OK;
  size_t _jpg_buf_len = 0;
  uint8_t * _jpg_buf = NULL;
  char * part_buf[64];

  res = httpd_resp_set_type(req, _STREAM_CONTENT_TYPE);
  if(res != ESP_OK) {
    return res;
  }

  while(true) {
    fb = esp_camera_fb_get();
    if (!fb) {
      Serial.println("[STREAM] ❌ Camera capture failed");
      res = ESP_FAIL;
    } else {
      if(fb->format != PIXFORMAT_JPEG) {
        bool jpeg_converted = frame2jpg(fb, 80, &_jpg_buf, &_jpg_buf_len);
        esp_camera_fb_return(fb);
        fb = NULL;
        if(!jpeg_converted) {
          Serial.println("[STREAM] ❌ JPEG compression failed");
          res = ESP_FAIL;
        }
      } else {
        _jpg_buf_len = fb->len;
        _jpg_buf = fb->buf;
      }
    }
    
    if(res == ESP_OK) {
      size_t hlen = snprintf((char *)part_buf, 64, _STREAM_PART, _jpg_buf_len);
      res = httpd_resp_send_chunk(req, (const char *)part_buf, hlen);
    }
    
    if(res == ESP_OK) {
      res = httpd_resp_send_chunk(req, (const char *)_jpg_buf, _jpg_buf_len);
    }
    
    if(res == ESP_OK) {
      res = httpd_resp_send_chunk(req, _STREAM_BOUNDARY, strlen(_STREAM_BOUNDARY));
    }
    
    if(fb) {
      esp_camera_fb_return(fb);
      fb = NULL;
      _jpg_buf = NULL;
    } else if(_jpg_buf) {
      free(_jpg_buf);
      _jpg_buf = NULL;
    }
    
    if(res != ESP_OK) {
      break;
    }
  }
  
  return res;
}

bool start_camera_server() {
  httpd_config_t config = HTTPD_DEFAULT_CONFIG();
  config.server_port = 81;
  
  httpd_uri_t stream_uri = {
    .uri       = "/stream",
    .method    = HTTP_GET,
    .handler   = stream_handler,
    .user_ctx  = NULL
  };
  
  if(httpd_start(&camera_httpd, &config) == ESP_OK) {
    httpd_register_uri_handler(camera_httpd, &stream_uri);
    Serial.println("[HTTP] ✅ Camera server started on port 81");
    Serial.printf("[HTTP] 📡 Stream URL: http://%s:81/stream\n", WiFi.localIP().toString().c_str());
    return true;
  }
  
  Serial.println("[HTTP] ❌ Failed to start camera server");
  return false;
}

// ============================================================================
// MQTT FUNCTIONS
// ============================================================================

void mqtt_callback(char* topic, byte* payload, unsigned int length) {
  String topicStr = String(topic);
  
  if(topicStr == topic_control) {
    // Parse control command
    DynamicJsonDocument doc(256);
    DeserializationError error = deserializeJson(doc, payload, length);
    
    if(error) {
      Serial.printf("[MQTT] ❌ JSON parse error: %s\n", error.c_str());
      return;
    }
    
    String command = doc["command"];
    String value = doc["value"];
    
    Serial.printf("[MQTT] 📥 Control: %s = %s\n", command.c_str(), value.c_str());
    
    // Execute command
    if(command == "buzzer") {
      digitalWrite(BUZZER_PIN, value == "on" ? HIGH : LOW);
      Serial.printf("[CONTROL] 🔊 Buzzer %s\n", value.c_str());
    }
    else if(command == "led") {
      if(value == "blink") {
        Serial.println("[CONTROL] 💡 LED blinking...");
        for(int i=0; i<3; i++) {
          digitalWrite(LED_PIN, HIGH);
          delay(200);
          digitalWrite(LED_PIN, LOW);
          delay(200);
        }
      } else {
        digitalWrite(LED_PIN, value == "on" ? HIGH : LOW);
        Serial.printf("[CONTROL] 💡 LED %s\n", value.c_str());
      }
    }
    else if(command == "relay") {
      digitalWrite(RELAY_PIN, value == "on" ? HIGH : LOW);
      Serial.printf("[CONTROL] ⚡ Relay %s\n", value.c_str());
    }
  }
}

void broadcast_ip() {
  if(!mqtt_client.connected()) {
    return;
  }
  
  // Create JSON payload
  DynamicJsonDocument doc(256);
  doc["ip"] = WiFi.localIP().toString();
  doc["stream_url"] = "http://" + WiFi.localIP().toString() + ":81/stream";
  doc["device_id"] = device_id;
  doc["signal"] = WiFi.RSSI();
  doc["uptime"] = millis() / 1000;
  
  String output;
  serializeJson(doc, output);
  
  // Publish to MQTT
  mqtt_client.publish(topic_ip_broadcast.c_str(), output.c_str());
  
  Serial.println();
  Serial.println("[MQTT] 📡 IP Broadcast:");
  Serial.printf("   IP: %s\n", WiFi.localIP().toString().c_str());
  Serial.printf("   Stream: http://%s:81/stream\n", WiFi.localIP().toString().c_str());
  Serial.printf("   Signal: %d dBm\n", WiFi.RSSI());
}

void reconnect_mqtt() {
  while(!mqtt_client.connected()) {
    Serial.print("[MQTT] 🔌 Connecting to broker...");
    
    if(mqtt_client.connect(device_id.c_str())) {
      Serial.println(" ✅ Connected!");
      
      // Subscribe to control topic
      mqtt_client.subscribe(topic_control.c_str());
      Serial.printf("[MQTT] 📡 Subscribed to: %s\n", topic_control.c_str());
      
      // Broadcast IP immediately
      broadcast_ip();
    } else {
      Serial.printf(" ❌ Failed (rc=%d)\n", mqtt_client.state());
      Serial.println("[MQTT] ⏳ Retry in 5 seconds...");
      delay(5000);
    }
  }
}

// ============================================================================
// SETUP
// ============================================================================

void setup() {
  Serial.begin(115200);
  Serial.println();
  Serial.println("================================================================================");
  Serial.println("🔥 ESP32-CAM Fire Detection System");
  Serial.println("================================================================================");
  
  // Initialize control pins
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_PIN, LOW);
  digitalWrite(RELAY_PIN, LOW);
  Serial.println("[SETUP] ✅ Control pins initialized");
  
  // Connect to WiFi
  Serial.printf("[WiFi] 🔌 Connecting to: %s\n", ssid);
  WiFi.begin(ssid, password);
  
  int wifi_retry = 0;
  while(WiFi.status() != WL_CONNECTED && wifi_retry < 30) {
    delay(500);
    Serial.print(".");
    wifi_retry++;
  }
  
  if(WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.println("[WiFi] ✅ Connected!");
    Serial.printf("[WiFi] 📡 IP Address: %s\n", WiFi.localIP().toString().c_str());
    Serial.printf("[WiFi] 📶 Signal: %d dBm\n", WiFi.RSSI());
  } else {
    Serial.println();
    Serial.println("[WiFi] ❌ Connection failed!");
    Serial.println("[SYSTEM] 🔄 Restarting in 5 seconds...");
    delay(5000);
    ESP.restart();
  }
  
  // Initialize camera
  if(!init_camera()) {
    Serial.println("[SYSTEM] ❌ Camera init failed!");
    Serial.println("[SYSTEM] 🔄 Restarting in 5 seconds...");
    delay(5000);
    ESP.restart();
  }
  
  // Start HTTP streaming server
  if(!start_camera_server()) {
    Serial.println("[SYSTEM] ❌ HTTP server failed!");
    Serial.println("[SYSTEM] 🔄 Restarting in 5 seconds...");
    delay(5000);
    ESP.restart();
  }
  
  // Setup MQTT
  mqtt_client.setServer(mqtt_server, mqtt_port);
  mqtt_client.setCallback(mqtt_callback);
  mqtt_client.setBufferSize(512);  // Small buffer (no images via MQTT)
  Serial.printf("[MQTT] ⚙️  Broker: %s:%d\n", mqtt_server, mqtt_port);
  
  Serial.println("================================================================================");
  Serial.println("✅ SYSTEM READY - Broadcasting IP every 30 seconds");
  Serial.println("================================================================================");
  Serial.println();
}

// ============================================================================
// MAIN LOOP
// ============================================================================

void loop() {
  // Check WiFi connection
  if(WiFi.status() != WL_CONNECTED) {
    Serial.println("[WiFi] ⚠️  Connection lost! Reconnecting...");
    WiFi.reconnect();
    delay(5000);
    return;
  }
  
  // Check MQTT connection
  if(!mqtt_client.connected()) {
    reconnect_mqtt();
  }
  mqtt_client.loop();
  
  // Broadcast IP periodically
  unsigned long now = millis();
  if(now - last_broadcast >= IP_BROADCAST_INTERVAL) {
    broadcast_ip();
    last_broadcast = now;
  }
  
  delay(100);  // Small delay
}
