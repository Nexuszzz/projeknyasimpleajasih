// ESP32-CAM Minimal MJPEG Streamer + MQTT IP Broadcasting
// Cocok untuk HOTSPOT HP (IP Dynamic)
// Broadcast IP via MQTT setiap kali connect
// 
// Endpoints:
//   /                 -> HTML view
//   /capture          -> single JPEG
//   :81/stream        -> MJPEG stream (untuk YOLO)
//   /led?on=1|0       -> kontrol flash LED
//   /set?size=...     -> ubah resolusi
//   /status           -> info JSON
//
// MQTT:
//   Topic: lab/zaks/esp32cam/ip
//   Payload: {"ip":"192.168.x.x","stream_url":"http://..."}

#include <WiFi.h>
#include "esp_camera.h"
#include <WebServer.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// ====== WiFi (SAMAKAN DGN DEVKIT/PC) ======
const char* WIFI_SSID = "RedmiNote13";
const char* WIFI_PASS = "naufal.453";

// ====== MQTT Configuration ======
const char* MQTT_SERVER = "13.213.57.228";
const int MQTT_PORT = 1883;
const char* MQTT_USER = "zaks";
const char* MQTT_PASSWORD = "engganngodinginginmcu";
const char* MQTT_CLIENT_ID = "esp32cam-fire";
const char* TOPIC_IP_ANNOUNCE = "lab/zaks/esp32cam/ip";
const char* TOPIC_EVENT = "lab/zaks/event";

// ====== Pin mapping AI Thinker ======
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
#define LED_FLASH_GPIO     4   // flash LED aktif HIGH

// ====== HTTP servers & MQTT ======
WebServer server(80);         // HTML, capture, control
WiFiServer streamServer(81);  // MJPEG stream
WiFiClient espClient;
PubSubClient mqtt(espClient);

// ====== State ======
unsigned long bootMs = 0;
unsigned long lastMqttAttempt = 0;
unsigned long lastIPBroadcast = 0;
const unsigned long MQTT_RETRY_INTERVAL = 5000;    // 5 detik retry MQTT
const unsigned long IP_BROADCAST_INTERVAL = 30000; // 30 detik broadcast IP
bool mqttConnected = false;

String chipIdString() {
  uint64_t id = ESP.getEfuseMac();
  char buf[17];
  snprintf(buf, sizeof(buf), "%04X%08X", (uint16_t)(id>>32), (uint32_t)id);
  return String(buf);
}

const char* frameSizeName(framesize_t fs) {
  switch (fs) {
    case FRAMESIZE_QQVGA:  return "qqvga";   // 160x120
    case FRAMESIZE_QVGA:   return "qvga";    // 320x240
    case FRAMESIZE_VGA:    return "vga";     // 640x480
    case FRAMESIZE_SVGA:   return "svga";    // 800x600
    case FRAMESIZE_XGA:    return "xga";     // 1024x768
    case FRAMESIZE_SXGA:   return "sxga";    // 1280x1024
    case FRAMESIZE_UXGA:   return "uxga";    // 1600x1200
    default:               return "custom";
  }
}

framesize_t parseFrameSize(String s) {
  s.toLowerCase();
  if (s == "qqvga") return FRAMESIZE_QQVGA;
  if (s == "qvga")  return FRAMESIZE_QVGA;
  if (s == "vga")   return FRAMESIZE_VGA;   // 640x480
  if (s == "svga")  return FRAMESIZE_SVGA;
  if (s == "xga")   return FRAMESIZE_XGA;
  if (s == "sxga")  return FRAMESIZE_SXGA;
  if (s == "uxga")  return FRAMESIZE_UXGA;
  return FRAMESIZE_VGA;
}

// DEFAULT: VGA 640x480 @ quality 14
bool initCamera(framesize_t fs=FRAMESIZE_VGA, int jpeg_quality=14, int fb_count=2) {
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer   = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href  = HREF_GPIO_NUM;
  config.pin_sscb_sda = SIOD_GPIO_NUM;
  config.pin_sscb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn  = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;

  config.xclk_freq_hz = 20000000;       // 20 MHz
  config.frame_size   = fs;             // DEFAULT VGA
  config.pixel_format = PIXFORMAT_JPEG; // stream JPEG
  config.jpeg_quality = jpeg_quality;   // 10..63 (kecil=lebih bagus)
  config.fb_count     = fb_count;       // 2 fb (butuh PSRAM)

  if (esp_camera_init(&config) != ESP_OK) return false;

  sensor_t* s = esp_camera_sensor_get();
  if (s) {
    s->set_brightness(s, 0);
    s->set_contrast(s, 0);
    s->set_saturation(s, 0);
    s->set_vflip(s, 1);
    s->set_hmirror(s, 0);
  }
  return true;
}

// ====== MQTT Functions ======
void connectMQTT() {
  if (!WiFi.isConnected()) return;
  
  // Jangan retry terlalu sering
  if (millis() - lastMqttAttempt < MQTT_RETRY_INTERVAL) return;
  lastMqttAttempt = millis();
  
  Serial.print("\n[MQTT] Connecting to ");
  Serial.print(MQTT_SERVER);
  Serial.print(":");
  Serial.println(MQTT_PORT);
  
  mqtt.setServer(MQTT_SERVER, MQTT_PORT);
  
  if (mqtt.connect(MQTT_CLIENT_ID, MQTT_USER, MQTT_PASSWORD)) {
    Serial.println("[MQTT] ✅ Connected!");
    mqttConnected = true;
    
    // Broadcast IP immediately
    broadcastIP();
    
    // Publish online event
    StaticJsonDocument<256> doc;
    doc["event"] = "esp32cam_online";
    doc["id"] = chipIdString();
    doc["ip"] = WiFi.localIP().toString();
    doc["rssi"] = WiFi.RSSI();
    doc["ts"] = millis();
    
    String payload;
    serializeJson(doc, payload);
    mqtt.publish(TOPIC_EVENT, payload.c_str());
    
  } else {
    Serial.print("[MQTT] ❌ Failed, rc=");
    Serial.println(mqtt.state());
    mqttConnected = false;
  }
}

void broadcastIP() {
  if (!mqtt.connected()) return;
  
  String ip = WiFi.localIP().toString();
  String streamUrl = "http://" + ip + ":81/stream";
  String snapshotUrl = "http://" + ip + "/capture";
  
  StaticJsonDocument<384> doc;
  doc["id"] = chipIdString();
  doc["ip"] = ip;
  doc["stream_url"] = streamUrl;
  doc["snapshot_url"] = snapshotUrl;
  doc["status_url"] = "http://" + ip + "/status";
  doc["hostname"] = "esp32cam-" + chipIdString();  // Add hostname field
  doc["rssi"] = WiFi.RSSI();
  doc["uptime"] = (millis() - bootMs) / 1000;
  doc["free_heap"] = ESP.getFreeHeap();
  doc["ts"] = millis();
  
  String payload;
  serializeJson(doc, payload);
  
  // Retained message = persistent, subscriber baru langsung dapat
  // QoS 1 = at least once delivery
  bool published = mqtt.publish(TOPIC_IP_ANNOUNCE, payload.c_str(), true);
  
  Serial.println("\n[MQTT] 📡 IP Broadcast:");
  Serial.print("   Topic: ");
  Serial.println(TOPIC_IP_ANNOUNCE);
  Serial.print("   Published: ");
  Serial.println(published ? "✅ SUCCESS" : "❌ FAILED");
  Serial.print("   IP: ");
  Serial.println(ip);
  Serial.print("   Stream: ");
  Serial.println(streamUrl);
  Serial.print("   Signal: ");
  Serial.print(WiFi.RSSI());
  Serial.println(" dBm");
  Serial.print("   Payload: ");
  Serial.println(payload);
}

// ====== HTTP Handlers ======
void handleRoot() {
  sensor_t* s = esp_camera_sensor_get();
  String html;
  html.reserve(2048);
  html += "<!doctype html><html><head><meta name='viewport' content='width=device-width'>";
  html += "<meta charset='UTF-8'>";
  html += "<title>ESP32-CAM Stream</title>";
  html += "<style>body{font-family:system-ui,Arial;margin:14px;background:#1e1e1e;color:#fff;} ";
  html += ".row{margin:8px 0} a{color:#4ecdc4;text-decoration:none} ";
  html += ".status{color:#4ecca3;font-weight:bold}</style>";
  html += "</head><body>";
  html += "<h2>🔥 ESP32-CAM Fire Detection</h2>";
  html += "<div class='row'><span class='status'>✅ Status: Online</span></div>";
  html += "<div class='row'><b>Chip ID:</b> " + chipIdString() + "</div>";
  html += "<div class='row'><b>IP:</b> " + WiFi.localIP().toString() + "</div>";
  html += "<div class='row'><b>Signal:</b> " + String(WiFi.RSSI()) + " dBm</div>";
  html += "<div class='row'><b>MQTT:</b> " + String(mqttConnected ? "✅ Connected" : "❌ Disconnected") + "</div>";
  html += "<hr>";
  html += "<div class='row'><img id='v' src='http://" + WiFi.localIP().toString() + ":81/stream' style='max-width:100%;border:2px solid #333'></div>";
  html += "<hr>";
  html += "<div class='row'><b>Controls:</b></div>";
  html += "<div class='row'><a href='/capture' target='_blank'>📸 Capture</a> | ";
  html += "<a href='/led?on=1'>💡 Flash ON</a> | <a href='/led?on=0'>💡 Flash OFF</a></div>";
  html += "<div class='row'><b>Resolution:</b> " + String(frameSizeName(s ? (framesize_t)s->status.framesize : FRAMESIZE_VGA));
  html += " | <b>Quality:</b> " + String(s ? s->status.quality : 14) + "</div>";
  html += "<div class='row'><b>Set:</b> ";
  html += "<a href='/set?size=qqvga&quality=12'>QQVGA/12</a> · ";
  html += "<a href='/set?size=qvga&quality=12'>QVGA/12</a> · ";
  html += "<a href='/set?size=vga&quality=14'>VGA/14</a></div>";
  html += "<hr>";
  html += "<div class='row'><b>Python Config:</b></div>";
  html += "<pre style='background:#2a2a2a;padding:10px;border-radius:5px;overflow:auto'>";
  html += "\"esp32_cam_url\": \"http://" + WiFi.localIP().toString() + ":81/stream\"</pre>";
  html += "<div class='row'><a href='/status' target='_blank'>📊 Status JSON</a></div>";
  html += "<hr>";
  html += "<div class='row' style='font-size:12px;color:#888'>Uptime: " + String((millis()-bootMs)/1000) + "s | ";
  html += "Free Heap: " + String(ESP.getFreeHeap()/1024) + " KB</div>";
  html += "</body></html>";
  server.send(200, "text/html", html);
}

void handleCapture() {
  camera_fb_t* fb = esp_camera_fb_get();
  if (!fb) { server.send(503, "text/plain", "Camera Busy"); return; }
  server.setContentLength(fb->len);
  server.send(200, "image/jpeg", "");
  WiFiClient c = server.client();
  c.write(fb->buf, fb->len);
  esp_camera_fb_return(fb);
}

void handleLed() {
  String on = server.hasArg("on") ? server.arg("on") : "";
  if (on == "1")       digitalWrite(LED_FLASH_GPIO, HIGH);
  else if (on == "0")  digitalWrite(LED_FLASH_GPIO, LOW);
  server.sendHeader("Location", "/", true);
  server.send(302, "text/plain", "OK");
}

void handleSet() {
  sensor_t* s = esp_camera_sensor_get();
  String size = server.hasArg("size") ? server.arg("size") : "";
  String qstr = server.hasArg("quality") ? server.arg("quality") : "";

  if (size.length()) {
    framesize_t fs = parseFrameSize(size);
    if (s) s->set_framesize(s, fs);
  }
  if (qstr.length()) {
    int q = constrain(server.arg("quality").toInt(), 10, 63);
    if (s) s->set_quality(s, q);
  }

  String resp = "{\"ok\":true,\"size\":\"";
  resp += frameSizeName((framesize_t)(s ? s->status.framesize : FRAMESIZE_VGA));
  resp += "\",\"quality\":";
  resp += (s ? s->status.quality : 14);
  resp += "}";
  server.send(200, "application/json", resp);
}

void handleStatus() {
  sensor_t* s = esp_camera_sensor_get();
  StaticJsonDocument<512> doc;
  
  doc["id"] = chipIdString();
  doc["ip"] = WiFi.localIP().toString();
  doc["stream_url"] = "http://" + WiFi.localIP().toString() + ":81/stream";
  doc["snapshot_url"] = "http://" + WiFi.localIP().toString() + "/capture";
  doc["size"] = frameSizeName((framesize_t)(s ? s->status.framesize : FRAMESIZE_VGA));
  doc["quality"] = (int)(s ? s->status.quality : 14);
  doc["uptime_s"] = (millis() - bootMs) / 1000UL;
  doc["free_heap"] = ESP.getFreeHeap();
  doc["rssi"] = WiFi.RSSI();
  doc["mqtt_connected"] = mqttConnected;
  
  String response;
  serializeJson(doc, response);
  
  server.send(200, "application/json", response);
}

// Stream loop untuk 1 client sampai disconnect
void streamClient(WiFiClient client) {
  const char* header =
    "HTTP/1.1 200 OK\r\n"
    "Content-Type: multipart/x-mixed-replace; boundary=frame\r\n"
    "Cache-Control: no-cache\r\n"
    "Connection: close\r\n\r\n";
  client.print(header);

  while (client.connected()) {
    camera_fb_t* fb = esp_camera_fb_get();
    if (!fb) { delay(10); continue; }

    client.print("--frame\r\n");
    client.print("Content-Type: image/jpeg\r\n");
    client.printf("Content-Length: %u\r\n\r\n", fb->len);
    client.write(fb->buf, fb->len);
    client.print("\r\n");

    esp_camera_fb_return(fb);
    delay(5); // kecilin untuk latency rendah
  }
  client.stop();
}

void setup() {
  pinMode(LED_FLASH_GPIO, OUTPUT);
  digitalWrite(LED_FLASH_GPIO, LOW);
  Serial.begin(115200);
  delay(200);
  
  Serial.println("\n\n========================================");
  Serial.println("🔥 ESP32-CAM Fire Detection");
  Serial.println("   MQTT IP Broadcasting");
  Serial.println("========================================");

  // DEFAULT VGA (640x480) + quality 14
  Serial.print("[CAM] Initializing camera... ");
  if (!initCamera(FRAMESIZE_VGA, 14, 2)) {
    Serial.println("❌ FAILED!");
    while (true) { delay(1000); }
  }
  Serial.println("✅ OK");

  // WiFi
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.printf("[WiFi] Connecting to %s", WIFI_SSID);
  int wifiAttempts = 0;
  while (WiFi.status() != WL_CONNECTED && wifiAttempts < 30) { 
    delay(500); 
    Serial.print("."); 
    wifiAttempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n[WiFi] ✅ Connected!");
    Serial.print("   IP: ");
    Serial.println(WiFi.localIP());
    Serial.print("   Gateway: ");
    Serial.println(WiFi.gatewayIP());
    Serial.print("   Signal: ");
    Serial.print(WiFi.RSSI());
    Serial.println(" dBm");
  } else {
    Serial.println("\n[WiFi] ❌ Connection failed!");
    Serial.println("   Restarting in 5 seconds...");
    delay(5000);
    ESP.restart();
  }

  // HTTP (port 80)
  server.on("/", handleRoot);
  server.on("/capture", handleCapture);
  server.on("/led", handleLed);
  server.on("/set", handleSet);
  server.on("/status", handleStatus);
  server.begin();
  Serial.println("[HTTP] ✅ Server started on port 80");

  // Stream server (port 81)
  streamServer.begin();
  Serial.println("[HTTP] ✅ Stream server started on port 81");

  // MQTT
  connectMQTT();

  bootMs = millis();
  
  Serial.println("\n========================================");
  Serial.println("🎉 READY!");
  Serial.println("========================================");
  Serial.println("Endpoints:");
  Serial.println("   http://" + WiFi.localIP().toString() + "/");
  Serial.println("   http://" + WiFi.localIP().toString() + "/capture");
  Serial.println("   http://" + WiFi.localIP().toString() + ":81/stream");
  Serial.println("   http://" + WiFi.localIP().toString() + "/status");
  Serial.println("\nMQTT Topic:");
  Serial.println("   " + String(TOPIC_IP_ANNOUNCE));
  Serial.println("========================================\n");
}

void loop() {
  // Handle HTTP requests
  server.handleClient();

  // Handle stream clients
  WiFiClient client = streamServer.available();
  if (client) {
    streamClient(client);
  }

  // MQTT maintenance
  if (WiFi.isConnected()) {
    if (!mqtt.connected()) {
      mqttConnected = false;
      connectMQTT();
    } else {
      mqtt.loop();
      
      // Periodic IP broadcast (every 30 seconds)
      if (millis() - lastIPBroadcast > IP_BROADCAST_INTERVAL) {
        broadcastIP();
        lastIPBroadcast = millis();
      }
    }
  }
  
  delay(10);
}
