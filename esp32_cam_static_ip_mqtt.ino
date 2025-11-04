/*
 * ESP32-CAM - STATIC IP + MQTT IP BROADCASTING
 * =============================================
 * Solusi untuk IP yang selalu berubah:
 * 1. Static IP Configuration
 * 2. Broadcast IP via MQTT
 * 3. mDNS hostname (esp32cam.local)
 * 
 * Hardware: ESP32-CAM (AI-Thinker)
 * Author: AI Assistant
 * Date: November 2025
 */

#include "esp_camera.h"
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// ==================== CONFIG ====================
// WiFi Credentials
const char* WIFI_SSID = "RedmiNote13";
const char* WIFI_PASSWORD = "naufal.453";

// Static IP Configuration (UBAH SESUAI NETWORK ANDA)
IPAddress local_IP(192, 168, 1, 184);      // IP tetap untuk ESP32-CAM
IPAddress gateway(192, 168, 1, 1);         // Gateway router (biasanya 192.168.1.1 atau 10.75.111.1)
IPAddress subnet(255, 255, 255, 0);        // Subnet mask
IPAddress primaryDNS(8, 8, 8, 8);          // Google DNS (optional)
IPAddress secondaryDNS(8, 8, 4, 4);        // Google DNS (optional)

// mDNS Hostname (akses via http://esp32cam.local)
const char* MDNS_NAME = "esp32cam";

// MQTT Configuration
const char* MQTT_SERVER = "13.213.57.228";
const int MQTT_PORT = 1883;
const char* MQTT_USER = "zaks";
const char* MQTT_PASSWORD = "engganngodinginginmcu";
const char* MQTT_CLIENT_ID = "esp32cam-fire";
const char* TOPIC_IP_ANNOUNCE = "lab/zaks/esp32cam/ip";
const char* TOPIC_EVENT = "lab/zaks/event";

// Camera Settings
#define CAMERA_MODEL_AI_THINKER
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

// ==================== GLOBALS ====================
WebServer server(80);
WiFiClient espClient;
PubSubClient mqtt(espClient);

unsigned long lastIPBroadcast = 0;
const unsigned long IP_BROADCAST_INTERVAL = 30000; // Broadcast IP every 30s
bool cameraInitialized = false;

// ==================== CAMERA INIT ====================
bool initCamera() {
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
  
  // Init with high specs to pre-allocate larger buffers
  if(psramFound()){
    config.frame_size = FRAMESIZE_UXGA;   // 1600x1200
    config.jpeg_quality = 10;
    config.fb_count = 2;
  } else {
    config.frame_size = FRAMESIZE_SVGA;   // 800x600
    config.jpeg_quality = 12;
    config.fb_count = 1;
  }
  
  // Camera init
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("❌ Camera init failed: 0x%x\n", err);
    return false;
  }
  
  // Sensor settings
  sensor_t * s = esp_camera_sensor_get();
  s->set_framesize(s, FRAMESIZE_VGA);      // 640x480 (optimal for YOLOv8)
  s->set_quality(s, 10);                   // Quality 0-63 (lower = better)
  s->set_brightness(s, 0);                 // -2 to 2
  s->set_contrast(s, 0);                   // -2 to 2
  s->set_saturation(s, 0);                 // -2 to 2
  
  Serial.println("✅ Camera initialized!");
  return true;
}

// ==================== WIFI ====================
void connectWiFi() {
  Serial.println("\n==================== WIFI ====================");
  Serial.print("Configuring Static IP: ");
  Serial.println(local_IP);
  
  // Configure static IP
  if (!WiFi.config(local_IP, gateway, subnet, primaryDNS, secondaryDNS)) {
    Serial.println("❌ Static IP configuration failed!");
  }
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  
  Serial.print("Connecting to: ");
  Serial.println(WIFI_SSID);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n✅ WiFi connected!");
    Serial.print("   IP Address: ");
    Serial.println(WiFi.localIP());
    Serial.print("   Gateway: ");
    Serial.println(WiFi.gatewayIP());
    Serial.print("   Subnet: ");
    Serial.println(WiFi.subnetMask());
    Serial.print("   Signal Strength: ");
    Serial.print(WiFi.RSSI());
    Serial.println(" dBm");
  } else {
    Serial.println("\n❌ WiFi connection failed!");
    Serial.println("   Restarting in 5 seconds...");
    delay(5000);
    ESP.restart();
  }
}

// ==================== mDNS ====================
void setupMDNS() {
  if (MDNS.begin(MDNS_NAME)) {
    Serial.println("\n==================== mDNS ====================");
    Serial.print("✅ mDNS started: http://");
    Serial.print(MDNS_NAME);
    Serial.println(".local");
    
    MDNS.addService("http", "tcp", 80);
    MDNS.addService("camera", "tcp", 81);
  } else {
    Serial.println("⚠️  mDNS failed to start");
  }
}

// ==================== MQTT ====================
void connectMQTT() {
  Serial.println("\n==================== MQTT ====================");
  Serial.print("Connecting to: ");
  Serial.print(MQTT_SERVER);
  Serial.print(":");
  Serial.println(MQTT_PORT);
  
  mqtt.setServer(MQTT_SERVER, MQTT_PORT);
  
  int attempts = 0;
  while (!mqtt.connected() && attempts < 5) {
    if (mqtt.connect(MQTT_CLIENT_ID, MQTT_USER, MQTT_PASSWORD)) {
      Serial.println("✅ MQTT connected!");
      
      // Announce IP address
      broadcastIP();
      
      // Publish online event
      StaticJsonDocument<256> doc;
      doc["event"] = "esp32cam_online";
      doc["ip"] = WiFi.localIP().toString();
      doc["hostname"] = String(MDNS_NAME) + ".local";
      doc["rssi"] = WiFi.RSSI();
      doc["ts"] = millis();
      
      String payload;
      serializeJson(doc, payload);
      mqtt.publish(TOPIC_EVENT, payload.c_str(), true); // retained
      
      Serial.println("📡 Announced online status via MQTT");
      
    } else {
      Serial.print("❌ MQTT failed, rc=");
      Serial.println(mqtt.state());
      delay(2000);
      attempts++;
    }
  }
}

void broadcastIP() {
  if (!mqtt.connected()) return;
  
  StaticJsonDocument<256> doc;
  doc["ip"] = WiFi.localIP().toString();
  doc["hostname"] = String(MDNS_NAME) + ".local";
  doc["stream_url"] = "http://" + WiFi.localIP().toString() + ":81/stream";
  doc["snapshot_url"] = "http://" + WiFi.localIP().toString() + "/capture";
  doc["rssi"] = WiFi.RSSI();
  doc["ts"] = millis();
  
  String payload;
  serializeJson(doc, payload);
  
  mqtt.publish(TOPIC_IP_ANNOUNCE, payload.c_str(), true); // retained message
  
  Serial.println("\n📡 IP Broadcast via MQTT:");
  Serial.print("   IP: ");
  Serial.println(WiFi.localIP());
  Serial.print("   Stream: http://");
  Serial.print(WiFi.localIP());
  Serial.println(":81/stream");
}

// ==================== HTTP HANDLERS ====================
void handleRoot() {
  String html = "<!DOCTYPE html><html><head><meta charset='UTF-8'>";
  html += "<meta name='viewport' content='width=device-width, initial-scale=1.0'>";
  html += "<title>ESP32-CAM Fire Detection</title>";
  html += "<style>body{font-family:Arial;margin:20px;background:#1e1e1e;color:#fff}";
  html += "h1{color:#ff6b35}a{color:#4ecdc4;text-decoration:none;display:block;margin:10px 0}";
  html += ".info{background:#2a2a2a;padding:15px;border-radius:8px;margin:10px 0}";
  html += ".status{color:#4ecca3;font-weight:bold}</style></head><body>";
  html += "<h1>🔥 ESP32-CAM Fire Detection</h1>";
  html += "<div class='info'>";
  html += "<p><span class='status'>✅ Status: Online</span></p>";
  html += "<p>📍 <b>IP Address:</b> " + WiFi.localIP().toString() + "</p>";
  html += "<p>📡 <b>Hostname:</b> " + String(MDNS_NAME) + ".local</p>";
  html += "<p>📶 <b>Signal:</b> " + String(WiFi.RSSI()) + " dBm</p>";
  html += "<p>⚡ <b>Uptime:</b> " + String(millis()/1000) + " seconds</p>";
  html += "</div>";
  html += "<h2>📹 Camera Access</h2>";
  html += "<a href='/capture'>📸 Take Snapshot</a>";
  html += "<a href='http://" + WiFi.localIP().toString() + ":81/stream' target='_blank'>🎥 Open Live Stream</a>";
  html += "<h2>⚙️ Configuration</h2>";
  html += "<pre>Python Config:\n";
  html += "\"esp32_cam_url\": \"http://" + WiFi.localIP().toString() + ":81/stream\"</pre>";
  html += "<h2>🔗 Quick Links</h2>";
  html += "<a href='/status'>📊 Status JSON</a>";
  html += "</body></html>";
  
  server.send(200, "text/html", html);
}

void handleCapture() {
  camera_fb_t * fb = esp_camera_fb_get();
  if (!fb) {
    server.send(500, "text/plain", "Camera capture failed");
    return;
  }
  
  server.sendHeader("Access-Control-Allow-Origin", "*");
  server.send_P(200, "image/jpeg", (const char *)fb->buf, fb->len);
  
  esp_camera_fb_return(fb);
}

void handleStatus() {
  StaticJsonDocument<512> doc;
  doc["status"] = "online";
  doc["ip"] = WiFi.localIP().toString();
  doc["hostname"] = String(MDNS_NAME) + ".local";
  doc["stream_url"] = "http://" + WiFi.localIP().toString() + ":81/stream";
  doc["snapshot_url"] = "http://" + WiFi.localIP().toString() + "/capture";
  doc["rssi"] = WiFi.RSSI();
  doc["uptime"] = millis() / 1000;
  doc["heap_free"] = ESP.getFreeHeap();
  doc["camera"] = cameraInitialized ? "OK" : "ERROR";
  
  String response;
  serializeJson(doc, response);
  
  server.sendHeader("Access-Control-Allow-Origin", "*");
  server.send(200, "application/json", response);
}

void handleNotFound() {
  server.send(404, "text/plain", "404 Not Found");
}

// ==================== SETUP ====================
void setup() {
  Serial.begin(115200);
  Serial.setDebugOutput(false);
  
  delay(1000);
  Serial.println("\n\n");
  Serial.println("========================================");
  Serial.println("🔥 ESP32-CAM FIRE DETECTION");
  Serial.println("   Static IP + MQTT Broadcasting");
  Serial.println("========================================");
  
  // Initialize camera
  cameraInitialized = initCamera();
  
  // Connect WiFi with static IP
  connectWiFi();
  
  // Setup mDNS
  setupMDNS();
  
  // Connect MQTT
  connectMQTT();
  
  // Setup HTTP server (Port 80)
  server.on("/", handleRoot);
  server.on("/capture", handleCapture);
  server.on("/status", handleStatus);
  server.onNotFound(handleNotFound);
  server.begin();
  Serial.println("\n✅ HTTP server started on port 80");
  
  // Start camera stream server (Port 81)
  startCameraServer();
  Serial.println("✅ Camera stream server started on port 81");
  
  Serial.println("\n========================================");
  Serial.println("🎉 READY!");
  Serial.println("========================================");
  Serial.print("📍 Stream URL: http://");
  Serial.print(WiFi.localIP());
  Serial.println(":81/stream");
  Serial.print("📍 Or use: http://");
  Serial.print(MDNS_NAME);
  Serial.println(".local:81/stream");
  Serial.println("========================================\n");
}

// ==================== LOOP ====================
void loop() {
  // Handle HTTP requests
  server.handleClient();
  
  // Maintain MQTT connection
  if (!mqtt.connected()) {
    Serial.println("⚠️  MQTT disconnected! Reconnecting...");
    connectMQTT();
  }
  mqtt.loop();
  
  // Periodic IP broadcast via MQTT
  if (millis() - lastIPBroadcast > IP_BROADCAST_INTERVAL) {
    broadcastIP();
    lastIPBroadcast = millis();
  }
  
  delay(10);
}

// ==================== CAMERA STREAM SERVER ====================
void startCameraServer() {
  // Stream handler will be registered on port 81
  // This is a simplified version - full implementation in app_httpd.cpp
  extern void startCameraStreamServer();
  startCameraStreamServer();
}

// Add this at the end of the file or in a separate app_httpd.cpp
#include "esp_http_server.h"

static const char* _STREAM_CONTENT_TYPE = "multipart/x-mixed-replace;boundary=frame";
static const char* _STREAM_BOUNDARY = "\r\n--frame\r\n";
static const char* _STREAM_PART = "Content-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n";

httpd_handle_t stream_httpd = NULL;

static esp_err_t stream_handler(httpd_req_t *req){
  camera_fb_t * fb = NULL;
  esp_err_t res = ESP_OK;
  size_t _jpg_buf_len = 0;
  uint8_t * _jpg_buf = NULL;
  char * part_buf[64];

  res = httpd_resp_set_type(req, _STREAM_CONTENT_TYPE);
  if(res != ESP_OK){
    return res;
  }

  while(true){
    fb = esp_camera_fb_get();
    if (!fb) {
      Serial.println("Camera capture failed");
      res = ESP_FAIL;
    } else {
      if(fb->format != PIXFORMAT_JPEG){
        bool jpeg_converted = frame2jpg(fb, 80, &_jpg_buf, &_jpg_buf_len);
        esp_camera_fb_return(fb);
        fb = NULL;
        if(!jpeg_converted){
          Serial.println("JPEG compression failed");
          res = ESP_FAIL;
        }
      } else {
        _jpg_buf_len = fb->len;
        _jpg_buf = fb->buf;
      }
    }
    if(res == ESP_OK){
      size_t hlen = snprintf((char *)part_buf, 64, _STREAM_PART, _jpg_buf_len);
      res = httpd_resp_send_chunk(req, (const char *)part_buf, hlen);
    }
    if(res == ESP_OK){
      res = httpd_resp_send_chunk(req, (const char *)_jpg_buf, _jpg_buf_len);
    }
    if(res == ESP_OK){
      res = httpd_resp_send_chunk(req, _STREAM_BOUNDARY, strlen(_STREAM_BOUNDARY));
    }
    if(fb){
      esp_camera_fb_return(fb);
      fb = NULL;
      _jpg_buf = NULL;
    } else if(_jpg_buf){
      free(_jpg_buf);
      _jpg_buf = NULL;
    }
    if(res != ESP_OK){
      break;
    }
  }
  return res;
}

void startCameraStreamServer(){
  httpd_config_t config = HTTPD_DEFAULT_CONFIG();
  config.server_port = 81;

  httpd_uri_t stream_uri = {
    .uri       = "/stream",
    .method    = HTTP_GET,
    .handler   = stream_handler,
    .user_ctx  = NULL
  };

  if (httpd_start(&stream_httpd, &config) == ESP_OK) {
    httpd_register_uri_handler(stream_httpd, &stream_uri);
  }
}
