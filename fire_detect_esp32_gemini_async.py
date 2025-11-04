"""
🔥 FIRE DETECTION WITH GEMINI 2.0 FLASH - ESP32-CAM VERSION (ASYNC OPTIMIZED)
Menerima stream dari ESP32-CAM via MQTT dengan Gemini AI verification
Features:
- Auto-discovery ESP32-CAM via MQTT
- Async Gemini verification (non-blocking)
- High sensitivity fire detection
- Image enhancement (CLAHE + Sharpening)
- MQTT control (buzzer, relay, LED)
- Real-time statistics
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time
import os
import json
import requests
import base64
import threading
from queue import Queue, Empty
import paho.mqtt.client as mqtt
from datetime import datetime
import sys
import urllib.request

print("\n" + "="*80)
print("🔥 ESP32-CAM FIRE DETECTION - YOLO + GEMINI 2.0 FLASH (ASYNC)")
print("="*80)
print()

# ============================================================================
# CONFIGURATION
# ============================================================================

# MQTT Configuration
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_KEEPALIVE = 60

# MQTT Topics (untuk discovery dan control saja)
TOPIC_DISCOVERY = "iot/fire/discovery"
TOPIC_IP_BROADCAST = "iot/fire/esp32/ip"  # ESP32 broadcast IP address
TOPIC_CONTROL_PREFIX = "iot/fire/control/"
TOPIC_STATUS_PREFIX = "iot/fire/status/"

# Gemini Configuration
GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY", "AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw")
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

# Model Configuration
MODEL_PATH = "fire_training/fire_yolov8n_best.pt"

# Detection Parameters
CONF_THRESHOLD = 0.20  # YOLO confidence threshold
MIN_AREA = 100  # Minimum detection area
GEMINI_COOLDOWN = 1.5  # Seconds between Gemini calls
GEMINI_SCORE_THRESHOLD = 0.40  # Gemini verification threshold (HIGH SENSITIVITY)

# Alert Configuration
BUZZER_DURATION = 2.0  # Seconds
RELAY_DURATION = 5.0  # Seconds
LED_BLINK_COUNT = 3

# ============================================================================
# GEMINI ASYNC VERIFIER CLASS
# ============================================================================

class GeminiVerifier:
    """Async Gemini verifier dengan threading untuk non-blocking"""
    
    def __init__(self, api_key, api_url):
        self.api_key = api_key
        self.api_url = api_url
        self.request_queue = Queue(maxsize=5)  # Max 5 pending requests
        self.result_queue = Queue()
        self.running = False
        self.worker_thread = None
        
        # Stats
        self.verified_count = 0
        self.rejected_count = 0
        self.error_count = 0
        self.total_requests = 0
        self.avg_response_time = 0
    
    def start(self):
        """Start async worker thread"""
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()
        print("✅ Gemini async worker started (non-blocking mode)")
    
    def stop(self):
        """Stop worker thread"""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=2)
    
    def _worker_loop(self):
        """Background worker untuk process Gemini requests"""
        while self.running:
            try:
                # Get request dari queue (timeout 0.5s)
                req_id, frame_bgr, yolo_conf, device_id = self.request_queue.get(timeout=0.5)
                
                start_time = time.time()
                
                # Process verification
                result = self._verify_fire(frame_bgr, yolo_conf)
                
                # Calculate response time
                response_time = time.time() - start_time
                self.avg_response_time = (self.avg_response_time * self.total_requests + response_time) / (self.total_requests + 1)
                self.total_requests += 1
                
                # Add device_id to result
                result["device_id"] = device_id
                result["response_time"] = response_time
                
                # Put result ke result queue
                self.result_queue.put((req_id, result))
                
            except Empty:
                continue
            except Exception as e:
                print(f"   ⚠️  Worker error: {e}")
    
    def _verify_fire(self, frame_bgr, yolo_conf):
        """Actual verification (runs in background thread)"""
        try:
            # ENHANCED IMAGE PROCESSING untuk better detection
            h, w = frame_bgr.shape[:2]
            
            # 1. Contrast enhancement (CLAHE) - better see flames in dark
            lab = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            l = clahe.apply(l)
            enhanced = cv2.merge([l, a, b])
            frame_bgr = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
            
            # 2. Sharpen untuk better flame edges
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            frame_bgr = cv2.filter2D(frame_bgr, -1, kernel)
            
            # Resize untuk faster processing
            if w > 600 or h > 600:
                scale = min(600/w, 600/h)
                frame_bgr = cv2.resize(frame_bgr, (int(w*scale), int(h*scale)), 
                                       interpolation=cv2.INTER_LINEAR)
            
            # Encode to JPEG base64 (higher quality untuk accuracy)
            ok, jpg = cv2.imencode(".jpg", frame_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
            if not ok:
                return {"status": "error", "reason": "Encode failed"}
            
            img_b64 = base64.b64encode(jpg.tobytes()).decode('utf-8')

            # Enhanced prompt untuk better accuracy
            prompt = f"""FIRE SAFETY ANALYSIS - YOLO detected fire with {yolo_conf:.2f} confidence.

CRITICAL: Analyze this image carefully for REAL FIRE/FLAMES.

✅ CONFIRM AS FIRE IF YOU SEE:
- Visible flames (orange, yellow, red, or blue fire)
- Bright glowing combustion
- Fire from lighter, candle, match, torch
- Smoke with visible flames
- Heat glow or fire reflection on surfaces
- ANY SIZE of real burning flame

❌ REJECT ONLY IF:
- Clearly just LED lights or lamps (no combustion)
- Obviously a TV/phone screen showing fire
- Colored clothing with no flame
- Sunset or ambient lighting only

⚠️ WHEN IN DOUBT: If it COULD be fire, mark as TRUE with lower score (0.5-0.7).
Better to have false positive than miss real fire!

Respond in JSON:
{{"is_fire": true/false, "score": 0.0-1.0, "reason": "specific details"}}

If you see ANY actual flame or combustion, respond is_fire=true."""

            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {"inline_data": {"mime_type": "image/jpeg", "data": img_b64}}
                    ]
                }],
                "generationConfig": {
                    "temperature": 0.4,
                    "maxOutputTokens": 300,
                    "responseMimeType": "application/json"
                }
            }

            # Call API
            response = requests.post(
                self.api_url,
                headers={
                    "Content-Type": "application/json",
                    "X-goog-api-key": self.api_key
                },
                json=payload,
                timeout=20
            )
            
            if response.status_code != 200:
                return {"status": "error", "reason": f"HTTP {response.status_code}"}
            
            # Parse response
            resp_json = response.json()
            
            if "candidates" not in resp_json or len(resp_json["candidates"]) == 0:
                return {"status": "error", "reason": "No candidates"}
            
            candidate = resp_json["candidates"][0]
            finish_reason = candidate.get("finishReason", "")
            
            if finish_reason == "SAFETY":
                return {"status": "error", "reason": "Safety block"}
            
            if "content" not in candidate:
                return {"status": "error", "reason": f"No content ({finish_reason})"}
            
            content = candidate["content"]
            
            if "parts" not in content or len(content["parts"]) == 0:
                return {"status": "error", "reason": "No parts"}
            
            text = content["parts"][0].get("text", "")
            
            if not text:
                return {"status": "error", "reason": "Empty text"}
            
            # Parse JSON
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            data = json.loads(text)
            
            is_fire = bool(data.get("is_fire", False))
            score = float(data.get("score", 0.0))
            reason = str(data.get("reason", ""))[:150]
            
            # Lower threshold untuk better detection
            if is_fire and score >= 0.40:
                self.verified_count += 1
                return {"status": "verified", "score": score, "reason": reason}
            else:
                self.rejected_count += 1
                return {"status": "rejected", "score": score, "reason": reason}
                
        except Exception as e:
            self.error_count += 1
            return {"status": "error", "reason": str(e)[:100]}
    
    def submit_verification(self, req_id, frame_bgr, yolo_conf, device_id):
        """Submit verification request (non-blocking)"""
        try:
            self.request_queue.put_nowait((req_id, frame_bgr.copy(), yolo_conf, device_id))
            return True
        except:
            return False  # Queue full
    
    def get_result(self):
        """Get verification result if available (non-blocking)"""
        try:
            return self.result_queue.get_nowait()
        except Empty:
            return None, None

# ============================================================================
# ESP32 CAMERA MANAGER CLASS
# ============================================================================

class ESP32CameraManager:
    """Manage multiple ESP32-CAM devices via MQTT + HTTP Stream"""
    
    def __init__(self, broker, port, keepalive):
        self.broker = broker
        self.port = port
        self.keepalive = keepalive
        
        # MQTT Client (callback API v2)
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, 
                                   client_id=f"fire_detector_{int(time.time())}")
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = self._on_disconnect
        
        # Device Management
        self.devices = {}  # device_id -> device_info
        self.frame_buffers = {}  # device_id -> latest frame
        self.frame_timestamps = {}  # device_id -> timestamp
        self.stream_threads = {}  # device_id -> stream thread
        
        # Connection state
        self.connected = False
        self.running = False
        
    def _on_connect(self, client, userdata, flags, reason_code, properties):
        """Callback saat connect ke MQTT broker (API v2)"""
        if reason_code == 0:
            print(f"✅ Connected to MQTT broker: {self.broker}:{self.port}")
            self.connected = True
            
            # Subscribe to IP broadcast topic
            self.client.subscribe(TOPIC_IP_BROADCAST)
            print(f"📡 Subscribed to: {TOPIC_IP_BROADCAST}")
            print("🔍 Listening for ESP32-CAM IP broadcasts...")
            
        else:
            print(f"❌ Connection failed with code {reason_code}")
            self.connected = False
    
    def _on_disconnect(self, client, userdata, rc):
        """Callback saat disconnect dari MQTT broker"""
        print(f"⚠️  Disconnected from MQTT broker (code: {rc})")
        self.connected = False
    
    def _on_message(self, client, userdata, msg):
        """Callback saat menerima MQTT message"""
        try:
            topic = msg.topic
            
            # Handle IP broadcast from ESP32-CAM
            if topic == TOPIC_IP_BROADCAST:
                payload = json.loads(msg.payload.decode())
                
                device_ip = payload.get("ip")
                stream_url = payload.get("stream_url")
                signal = payload.get("signal", 0)
                
                if device_ip and stream_url:
                    device_id = f"ESP32CAM_{device_ip.replace('.', '_')}"
                    
                    if device_id not in self.devices:
                        self.devices[device_id] = {
                            "id": device_id,
                            "ip": device_ip,
                            "stream_url": stream_url,
                            "signal": signal,
                            "model": "ESP32-CAM",
                            "last_seen": time.time(),
                            "frame_count": 0
                        }
                        
                        print(f"✅ Device discovered: {device_id}")
                        print(f"   IP: {device_ip}")
                        print(f"   Stream: {stream_url}")
                        print(f"   Signal: {signal} dBm")
                        
                        # Start HTTP stream thread
                        self._start_stream_thread(device_id)
                    else:
                        # Update existing device
                        self.devices[device_id]["last_seen"] = time.time()
                        self.devices[device_id]["signal"] = signal
                        
        except Exception as e:
            print(f"⚠️  Message handling error: {e}")
    
    def _start_stream_thread(self, device_id):
        """Start HTTP stream reading thread untuk device"""
        if device_id in self.stream_threads:
            return  # Already running
        
        device = self.devices[device_id]
        stream_url = device["stream_url"]
        
        def stream_reader():
            """Read HTTP stream in background thread"""
            import urllib.request
            
            print(f"🎥 Starting stream reader for {device_id}...")
            
            while self.running and device_id in self.devices:
                try:
                    # Open stream
                    stream = urllib.request.urlopen(stream_url, timeout=5)
                    bytes_data = b''
                    
                    while self.running:
                        # Read stream data
                        chunk = stream.read(1024)
                        if not chunk:
                            break
                        
                        bytes_data += chunk
                        
                        # Find JPEG boundaries
                        a = bytes_data.find(b'\xff\xd8')  # JPEG start
                        b = bytes_data.find(b'\xff\xd9')  # JPEG end
                        
                        if a != -1 and b != -1:
                            jpg = bytes_data[a:b+2]
                            bytes_data = bytes_data[b+2:]
                            
                            # Decode frame
                            nparr = np.frombuffer(jpg, np.uint8)
                            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                            
                            if frame is not None:
                                self.frame_buffers[device_id] = frame
                                self.frame_timestamps[device_id] = time.time()
                                self.devices[device_id]["frame_count"] += 1
                                self.devices[device_id]["last_seen"] = time.time()
                    
                    stream.close()
                    
                except Exception as e:
                    print(f"⚠️  Stream error ({device_id}): {e}")
                    time.sleep(2)  # Wait before retry
            
            print(f"🛑 Stream reader stopped for {device_id}")
        
        # Start thread
        thread = threading.Thread(target=stream_reader, daemon=True)
        thread.start()
        self.stream_threads[device_id] = thread
        print(f"✅ Stream thread started for {device_id}")
    
    def connect(self):
        """Connect to MQTT broker"""
        try:
            print(f"🔌 Connecting to MQTT broker: {self.broker}:{self.port}...")
            self.client.connect(self.broker, self.port, self.keepalive)
            self.client.loop_start()
            self.running = True
            
            # Wait for connection
            timeout = 10
            start = time.time()
            while not self.connected and (time.time() - start) < timeout:
                time.sleep(0.1)
            
            if not self.connected:
                print("❌ Connection timeout!")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from MQTT broker"""
        self.running = False
        
        # Wait for stream threads to stop
        for device_id, thread in self.stream_threads.items():
            if thread.is_alive():
                print(f"🛑 Stopping stream for {device_id}...")
                thread.join(timeout=2)
        
        self.client.loop_stop()
        self.client.disconnect()
        print("🔌 Disconnected from MQTT broker")
    
    def send_control(self, device_id, command, value=None):
        """Send control command to ESP32 device"""
        topic = f"{TOPIC_CONTROL_PREFIX}{device_id}"
        payload = {
            "command": command,
            "value": value,
            "timestamp": time.time()
        }
        self.client.publish(topic, json.dumps(payload))
    
    def get_frame(self, device_id):
        """Get latest frame from device"""
        return self.frame_buffers.get(device_id, None)
    
    def get_devices(self):
        """Get list of discovered devices"""
        return list(self.devices.values())
    
    def wait_for_devices(self, timeout=30):
        """Wait for at least one device to be discovered"""
        print(f"⏳ Waiting for ESP32-CAM IP broadcasts (timeout: {timeout}s)...")
        print("   Make sure ESP32-CAM is powered on and broadcasting to MQTT...")
        start = time.time()
        
        while (time.time() - start) < timeout:
            if len(self.devices) > 0:
                # Wait extra 2 seconds for stream to start
                print("✅ Device found! Waiting for stream to start...")
                time.sleep(2)
                print(f"✅ Ready with {len(self.devices)} device(s)")
                return True
            time.sleep(0.5)
        
        print("❌ No devices found!")
        print("   Troubleshooting:")
        print("   1. Check ESP32-CAM is connected to WiFi")
        print("   2. Verify MQTT broker is accessible")
        print(f"   3. ESP32 should publish to: {TOPIC_IP_BROADCAST}")
        return False

# ============================================================================
# MAIN FIRE DETECTION SYSTEM
# ============================================================================

class FireDetectionSystem:
    """Main fire detection system dengan ESP32-CAM dan Gemini AI"""
    
    def __init__(self):
        # Load YOLO model
        print("📦 Loading YOLO model...")
        self.model = YOLO(MODEL_PATH)
        print("✅ YOLO loaded!")
        
        # Initialize Gemini
        print(f"🤖 Initializing Gemini AI ({GEMINI_MODEL})...")
        if self._test_gemini():
            self.gemini_verifier = GeminiVerifier(GEMINI_API_KEY, GEMINI_API_URL)
            self.gemini_verifier.start()
            self.use_gemini = True
        else:
            print("⚠️  Gemini disabled - using YOLO only")
            self.gemini_verifier = None
            self.use_gemini = False
        
        # Initialize ESP32 Manager
        print()
        self.esp32_manager = ESP32CameraManager(MQTT_BROKER, MQTT_PORT, MQTT_KEEPALIVE)
        
        # Detection state
        self.pending_verifications = {}
        self.next_req_id = 0
        self.last_gemini_time = {}  # device_id -> timestamp
        
        # Statistics
        self.stats = {
            "yolo_detections": 0,
            "gemini_verified": 0,
            "gemini_rejected": 0,
            "alerts_sent": 0,
            "start_time": time.time()
        }
    
    def _test_gemini(self):
        """Test Gemini API connection"""
        try:
            print("🔍 Testing Gemini API connection...")
            test_payload = {
                "contents": [{
                    "parts": [{"text": "Hello"}]
                }]
            }
            
            response = requests.post(
                GEMINI_API_URL,
                headers={
                    "Content-Type": "application/json",
                    "X-goog-api-key": GEMINI_API_KEY
                },
                json=test_payload,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ Gemini {GEMINI_MODEL} ready! (REST API)")
                return True
            else:
                print(f"⚠️  API test failed: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            print(f"⚠️  Gemini initialization error: {e}")
            return False
    
    def start(self):
        """Start the fire detection system"""
        # Connect to MQTT
        if not self.esp32_manager.connect():
            print("❌ Failed to connect to MQTT broker!")
            return False
        
        # Wait for devices
        if not self.esp32_manager.wait_for_devices():
            print("❌ No ESP32-CAM devices found!")
            self.esp32_manager.disconnect()
            return False
        
        # Print configuration
        print()
        print("="*80)
        print("DETECTION SETTINGS")
        print("="*80)
        print(f"YOLO Confidence: {CONF_THRESHOLD}")
        print(f"Gemini Verification: {'ENABLED (ASYNC)' if self.use_gemini else 'DISABLED'}")
        print(f"Gemini Score Threshold: {GEMINI_SCORE_THRESHOLD} (HIGH SENSITIVITY)")
        print(f"Gemini Cooldown: {GEMINI_COOLDOWN} seconds")
        print(f"MQTT Broker: {MQTT_BROKER}:{MQTT_PORT}")
        print()
        
        # Print devices
        print("📱 DISCOVERED DEVICES:")
        for device in self.esp32_manager.get_devices():
            print(f"   • {device['id']} - {device['ip']} ({device['model']})")
        print()
        
        print("="*80)
        print("DETECTION ACTIVE - Press 'q' to quit")
        print("="*80)
        print()
        
        return True
    
    def process_frame(self, device_id, frame):
        """Process single frame from ESP32-CAM"""
        if frame is None:
            return None
        
        # Process pending Gemini results
        if self.gemini_verifier:
            req_id, result = self.gemini_verifier.get_result()
            if req_id is not None and req_id in self.pending_verifications:
                det_info = self.pending_verifications[req_id]
                
                if result and result["status"] == "verified":
                    self.stats["gemini_verified"] += 1
                    det_info["is_verified"] = True
                    det_info["gemini_score"] = result["score"]
                    
                    print(f"✅ [{device_id}] Gemini VERIFIED: {result['score']:.2f}")
                    print(f"   Reason: {result['reason']}")
                    
                    # Send alert to ESP32
                    self._send_alert(result.get("device_id", device_id), result)
                    
                elif result and result["status"] == "rejected":
                    self.stats["gemini_rejected"] += 1
                    det_info["show"] = False
                    print(f"❌ [{device_id}] Gemini REJECTED: {result['score']:.2f}")
                    print(f"   Reason: {result['reason']}")
                else:
                    print(f"⚠️  [{device_id}] Gemini ERROR: {result.get('reason', 'Unknown')}")
                
                del self.pending_verifications[req_id]
        
        # YOLO detection
        results = self.model(frame, conf=CONF_THRESHOLD, verbose=False)
        
        detections = []
        
        for r in results:
            for box in r.boxes:
                conf = float(box.conf[0])
                bbox = [int(v) for v in box.xyxy[0].tolist()]
                x1, y1, x2, y2 = bbox
                
                # Area check
                area = (x2 - x1) * (y2 - y1)
                if area < MIN_AREA:
                    continue
                
                self.stats["yolo_detections"] += 1
                
                det_info = {
                    "bbox": bbox,
                    "conf": conf,
                    "is_verified": False,
                    "gemini_score": 0.0,
                    "show": True,
                    "submitted_to_gemini": False,
                    "device_id": device_id
                }
                
                # Submit to Gemini
                if self.gemini_verifier:
                    current_time = time.time()
                    last_time = self.last_gemini_time.get(device_id, 0)
                    
                    if current_time - last_time > GEMINI_COOLDOWN:
                        roi = frame[y1:y2, x1:x2]
                        if roi.size > 0:
                            if self.gemini_verifier.submit_verification(self.next_req_id, roi, conf, device_id):
                                self.pending_verifications[self.next_req_id] = det_info
                                det_info["submitted_to_gemini"] = True
                                self.last_gemini_time[device_id] = current_time
                                self.next_req_id += 1
                                
                                pending_count = len(self.pending_verifications)
                                print(f"📤 [{device_id}] Submitted to Gemini (YOLO: {conf:.2f}, pending: {pending_count})")
                
                detections.append(det_info)
        
        # Draw detections
        for det in detections:
            if not det["show"]:
                continue
            
            x1, y1, x2, y2 = det["bbox"]
            
            if det["is_verified"]:
                label = f"VERIFIED ({det['gemini_score']:.2f})"
                color = (0, 255, 0)  # Green
                thick = 4
            elif det["submitted_to_gemini"]:
                label = f"FIRE {det['conf']:.2f} (verifying...)"
                color = (0, 165, 255)  # Orange
                thick = 2
            else:
                label = f"FIRE {det['conf']:.2f}"
                color = (0, 255, 255)  # Yellow
                thick = 2
            
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, thick)
            
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 10, y1), color, -1)
            cv2.putText(frame, label, (x1 + 5, y1 - 6),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def _send_alert(self, device_id, result):
        """Send alert commands to ESP32 device"""
        try:
            # Buzzer ON
            self.esp32_manager.send_control(device_id, "buzzer", "on")
            
            # LED Blink
            self.esp32_manager.send_control(device_id, "led", "blink")
            
            # Relay ON (if needed)
            # self.esp32_manager.send_control(device_id, "relay", "on")
            
            self.stats["alerts_sent"] += 1
            
            print(f"🚨 [{device_id}] ALERT SENT - Fire verified by Gemini!")
            
        except Exception as e:
            print(f"⚠️  Alert send error: {e}")
    
    def add_info_panel(self, frame, device_id):
        """Add info panel to frame"""
        h, w = frame.shape[:2]
        
        # Info panel background
        cv2.rectangle(frame, (0, 0), (w, 140), (0, 0, 0), -1)
        
        # Title
        cv2.putText(frame, f"ESP32-CAM: {device_id}", (10, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Stats
        info = f"YOLO: {self.stats['yolo_detections']} | Verified: {self.stats['gemini_verified']} | Rejected: {self.stats['gemini_rejected']}"
        cv2.putText(frame, info, (10, 55),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Gemini status
        if self.gemini_verifier:
            pending = len(self.pending_verifications)
            mode = f"Gemini: ASYNC ({pending} pending)"
            mode_color = (0, 255, 0)
        else:
            mode = "Gemini: DISABLED"
            mode_color = (0, 140, 255)
        
        cv2.putText(frame, mode, (10, 80),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, mode_color, 1)
        
        # Device info
        device_info = self.esp32_manager.devices.get(device_id, {})
        uptime = int(time.time() - self.stats["start_time"])
        status = f"IP: {device_info.get('ip', 'unknown')} | Uptime: {uptime}s | Alerts: {self.stats['alerts_sent']}"
        cv2.putText(frame, status, (10, 105),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
        
        # Gemini stats
        if self.gemini_verifier:
            stats = f"Gemini: ✓{self.gemini_verifier.verified_count} ✗{self.gemini_verifier.rejected_count} ⚠{self.gemini_verifier.error_count}"
            cv2.putText(frame, stats, (10, 130),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.45, (100, 200, 255), 1)
        
        return frame
    
    def run(self):
        """Main detection loop"""
        if not self.start():
            return
        
        try:
            fps_time = time.time()
            fps_counter = 0
            fps = 0
            
            while True:
                # Get frames from all devices
                devices = self.esp32_manager.get_devices()
                
                if not devices:
                    print("⚠️  No active devices")
                    time.sleep(1)
                    continue
                
                for device in devices:
                    device_id = device["id"]
                    frame = self.esp32_manager.get_frame(device_id)
                    
                    if frame is not None:
                        # Process frame
                        processed_frame = self.process_frame(device_id, frame)
                        
                        if processed_frame is not None:
                            # Add info panel
                            display_frame = self.add_info_panel(processed_frame, device_id)
                            
                            # Calculate FPS
                            fps_counter += 1
                            if time.time() - fps_time >= 1.0:
                                fps = fps_counter
                                fps_counter = 0
                                fps_time = time.time()
                            
                            # Add FPS
                            cv2.putText(display_frame, f"FPS: {fps}", (display_frame.shape[1] - 100, 30),
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                            
                            # Show frame
                            cv2.imshow(f"Fire Detection - {device_id}", display_frame)
                
                # Check for quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                
        except KeyboardInterrupt:
            print("\n⚠️  Interrupted by user")
        
        finally:
            self.stop()
    
    def stop(self):
        """Stop the system"""
        print("\n🛑 Stopping fire detection system...")
        
        # Stop Gemini worker
        if self.gemini_verifier:
            self.gemini_verifier.stop()
        
        # Disconnect MQTT
        self.esp32_manager.disconnect()
        
        # Close windows
        cv2.destroyAllWindows()
        
        # Print final stats
        self.print_stats()
    
    def print_stats(self):
        """Print final statistics"""
        print("\n" + "="*80)
        print("📊 FINAL STATISTICS")
        print("="*80)
        print(f"YOLO Detections: {self.stats['yolo_detections']}")
        
        if self.gemini_verifier:
            print(f"Gemini Verified: {self.stats['gemini_verified']}")
            print(f"Gemini Rejected: {self.stats['gemini_rejected']}")
            print(f"Gemini Errors: {self.gemini_verifier.error_count}")
            print(f"Average Response Time: {self.gemini_verifier.avg_response_time:.2f}s")
            
            if self.stats['yolo_detections'] > 0:
                accuracy = (self.stats['gemini_verified'] / self.stats['yolo_detections'] * 100)
                print(f"Accuracy (after Gemini): {accuracy:.1f}%")
        
        print(f"Alerts Sent: {self.stats['alerts_sent']}")
        
        uptime = int(time.time() - self.stats["start_time"])
        print(f"Total Uptime: {uptime}s ({uptime//60}m {uptime%60}s)")
        
        print("\n✅ System stopped")

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    try:
        system = FireDetectionSystem()
        system.run()
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
