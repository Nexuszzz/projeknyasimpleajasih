/*
 * ESP32 DEVKIT - MQTT SUBSCRIBER FOR FIRE ALERTS
 * ===============================================
 * Subscribe to fire alerts from Python detector
 * React with buzzer, LED, relay, etc.
 * 
 * Hardware:
 * - ESP32 DevKit
 * - Buzzer on GPIO 25
 * - LED on GPIO 2 (built-in)
 * - Relay on GPIO 26 (optional)
 * 
 * Author: AI Assistant
 * Date: October 29, 2025
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// ==================== CONFIG ====================
// WiFi
const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// MQTT
const char* MQTT_SERVER = "13.213.57.228";
const int MQTT_PORT = 1883;
const char* MQTT_USER = "zaks";
const char* MQTT_PASSWORD = "engganngodinginginmcu";
const char* MQTT_CLIENT_ID = "esp32-devkit-subscriber";

// Topics
const char* TOPIC_ALERT = "lab/zaks/alert";
const char* TOPIC_EVENT = "lab/zaks/event";

// Hardware Pins
#define PIN_BUZZER 25
#define PIN_LED 2
#define PIN_RELAY 26

// Alert settings
#define ALERT_DURATION 5000  // 5 seconds
#define BUZZER_FREQ 2000     // 2 kHz

// ==================== GLOBALS ====================
WiFiClient espClient;
PubSubClient mqtt(espClient);

unsigned long lastAlertTime = 0;
bool alertActive = false;
int alertCount = 0;

// ==================== SETUP ====================
void setup() {
  Serial.begin(115200);
  Serial.println("\n\n");
  Serial.println("=====================================");
  Serial.println("ESP32 MQTT SUBSCRIBER - FIRE ALERTS");
  Serial.println("=====================================");
  
  // Setup pins
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_RELAY, OUTPUT);
  
  digitalWrite(PIN_LED, LOW);
  digitalWrite(PIN_RELAY, LOW);
  
  // Test buzzer
  Serial.println("Testing buzzer...");
  tone(PIN_BUZZER, BUZZER_FREQ, 200);
  delay(200);
  noTone(PIN_BUZZER);
  
  // Connect WiFi
  connectWiFi();
  
  // Connect MQTT
  mqtt.setServer(MQTT_SERVER, MQTT_PORT);
  mqtt.setCallback(mqttCallback);
  connectMQTT();
  
  Serial.println("✅ Ready to receive alerts!");
  Serial.println("=====================================\n");
}

// ==================== WIFI ====================
void connectWiFi() {
  Serial.print("Connecting to WiFi: ");
  Serial.println(WIFI_SSID);
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n✅ WiFi connected!");
    Serial.print("   IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\n❌ WiFi connection failed!");
    Serial.println("   Restarting in 5 seconds...");
    delay(5000);
    ESP.restart();
  }
}

// ==================== MQTT ====================
void connectMQTT() {
  Serial.print("Connecting to MQTT: ");
  Serial.print(MQTT_SERVER);
  Serial.print(":");
  Serial.println(MQTT_PORT);
  
  int attempts = 0;
  while (!mqtt.connected() && attempts < 5) {
    if (mqtt.connect(MQTT_CLIENT_ID, MQTT_USER, MQTT_PASSWORD)) {
      Serial.println("✅ MQTT connected!");
      
      // Subscribe to topics
      mqtt.subscribe(TOPIC_ALERT);
      Serial.print("   Subscribed to: ");
      Serial.println(TOPIC_ALERT);
      
      mqtt.subscribe(TOPIC_EVENT);
      Serial.print("   Subscribed to: ");
      Serial.println(TOPIC_EVENT);
      
      // Publish online event
      String payload = "{\"event\":\"devkit_online\",\"ts\":" + String(millis()) + "}";
      mqtt.publish(TOPIC_EVENT, payload.c_str());
      
    } else {
      Serial.print("❌ MQTT failed, rc=");
      Serial.println(mqtt.state());
      delay(2000);
      attempts++;
    }
  }
  
  if (!mqtt.connected()) {
    Serial.println("❌ MQTT connection failed! Restarting...");
    delay(5000);
    ESP.restart();
  }
}

// ==================== MQTT CALLBACK ====================
void mqttCallback(char* topic, byte* payload, unsigned int length) {
  // Convert payload to string
  String message = "";
  for (int i = 0; i < length; i++) {
    message += (char)payload[i];
  }
  
  Serial.println("\n📥 MQTT Message Received:");
  Serial.print("   Topic: ");
  Serial.println(topic);
  Serial.print("   Payload: ");
  Serial.println(message);
  
  // Parse JSON
  StaticJsonDocument<512> doc;
  DeserializationError error = deserializeJson(doc, message);
  
  if (error) {
    Serial.print("   ❌ JSON parse error: ");
    Serial.println(error.c_str());
    return;
  }
  
  // Handle ALERT topic
  if (String(topic) == TOPIC_ALERT) {
    handleFireAlert(doc);
  }
  // Handle EVENT topic
  else if (String(topic) == TOPIC_EVENT) {
    handleEvent(doc);
  }
}

// ==================== FIRE ALERT HANDLER ====================
void handleFireAlert(JsonDocument& doc) {
  String alert = doc["alert"] | "unknown";
  
  if (alert == "flame_detected") {
    float confidence = doc["confidence"] | 0.0;
    String level = doc["level"] | "UNKNOWN";
    String src = doc["src"] | "unknown";
    
    Serial.println("\n🔥🔥🔥 FIRE ALERT! 🔥🔥🔥");
    Serial.print("   Source: ");
    Serial.println(src);
    Serial.print("   Confidence: ");
    Serial.print(confidence * 100);
    Serial.println("%");
    Serial.print("   Level: ");
    Serial.println(level);
    
    // Trigger alert
    triggerAlert(level, confidence);
    
    alertCount++;
    Serial.print("   Total alerts: ");
    Serial.println(alertCount);
  }
}

// ==================== EVENT HANDLER ====================
void handleEvent(JsonDocument& doc) {
  String event = doc["event"] | "unknown";
  
  Serial.print("   Event: ");
  Serial.println(event);
  
  if (event == "ultra_online") {
    Serial.println("   ✅ Python detector is online!");
    // Blink LED 3 times
    for (int i = 0; i < 3; i++) {
      digitalWrite(PIN_LED, HIGH);
      delay(100);
      digitalWrite(PIN_LED, LOW);
      delay(100);
    }
  }
  else if (event == "ultra_offline") {
    Serial.println("   ⚠️  Python detector went offline!");
  }
  else if (event == "heartbeat") {
    float fps = doc["fps"] | 0.0;
    int detections = doc["detections"] | 0;
    Serial.print("   Detector status: FPS=");
    Serial.print(fps);
    Serial.print(" Detections=");
    Serial.println(detections);
  }
}

// ==================== TRIGGER ALERT ====================
void triggerAlert(String level, float confidence) {
  alertActive = true;
  lastAlertTime = millis();
  
  // LED ON
  digitalWrite(PIN_LED, HIGH);
  
  // Relay ON (can be used for sprinkler, siren, etc.)
  digitalWrite(PIN_RELAY, HIGH);
  
  // Buzzer pattern based on level
  if (level == "CRITICAL") {
    // Fast beeping for critical
    for (int i = 0; i < 10; i++) {
      tone(PIN_BUZZER, BUZZER_FREQ);
      delay(100);
      noTone(PIN_BUZZER);
      delay(100);
    }
  }
  else if (level == "HIGH") {
    // Medium beeping for high
    for (int i = 0; i < 5; i++) {
      tone(PIN_BUZZER, BUZZER_FREQ);
      delay(200);
      noTone(PIN_BUZZER);
      delay(200);
    }
  }
  else {
    // Slow beeping for medium
    for (int i = 0; i < 3; i++) {
      tone(PIN_BUZZER, BUZZER_FREQ);
      delay(500);
      noTone(PIN_BUZZER);
      delay(500);
    }
  }
}

// ==================== DEACTIVATE ALERT ====================
void deactivateAlert() {
  digitalWrite(PIN_LED, LOW);
  digitalWrite(PIN_RELAY, LOW);
  noTone(PIN_BUZZER);
  alertActive = false;
  Serial.println("✅ Alert deactivated");
}

// ==================== MAIN LOOP ====================
void loop() {
  // Maintain MQTT connection
  if (!mqtt.connected()) {
    Serial.println("⚠️  MQTT disconnected! Reconnecting...");
    connectMQTT();
  }
  mqtt.loop();
  
  // Auto-deactivate alert after duration
  if (alertActive && (millis() - lastAlertTime > ALERT_DURATION)) {
    deactivateAlert();
  }
  
  // Blink LED slowly when idle (heartbeat)
  if (!alertActive) {
    static unsigned long lastBlink = 0;
    if (millis() - lastBlink > 2000) {
      digitalWrite(PIN_LED, !digitalRead(PIN_LED));
      lastBlink = millis();
    }
  }
}
