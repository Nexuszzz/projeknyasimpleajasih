"""
🔥 ESP32-CAM Fire Detection - Direct HTTP Stream (Simplified)
Connect directly to ESP32-CAM HTTP stream
No MQTT required - just enter ESP32-CAM IP address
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
from datetime import datetime
import urllib.request
import socket

print("\n" + "="*80)
print("🔥 ESP32-CAM FIRE DETECTION - DIRECT HTTP STREAM")
print("="*80)
print()

# ============================================================================
# CONFIGURATION
# ============================================================================

# Gemini Configuration
GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY", "AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw")
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

# Model Configuration
MODEL_PATH = "fire_training/fire_yolov8n_best.pt"

# Detection Parameters
CONF_THRESHOLD = 0.25  # Higher untuk reduce load
MIN_AREA = 150  # Higher untuk filter noise
GEMINI_COOLDOWN = 2.0  # Longer cooldown untuk reduce API calls
GEMINI_SCORE_THRESHOLD = 0.40

# Performance Settings
PROCESS_EVERY_N_FRAMES = 2  # Process every 2nd frame (skip frames)
DISPLAY_SCALE = 1.0  # Display scale (1.0 = original, 0.75 = smaller)
MAX_QUEUE_SIZE = 2  # Small queue untuk low latency

# Connection Settings
STREAM_TIMEOUT = 5  # Stream read timeout (seconds)
RECONNECT_DELAY = 2  # Delay before reconnect (seconds)
MAX_RECONNECT_ATTEMPTS = 999  # Infinite reconnect
CHUNK_SIZE = 8192  # Larger chunks untuk stability (8KB)

# ============================================================================
# GEMINI VERIFIER (Same as webcam version)
# ============================================================================

class GeminiVerifier:
    """Async Gemini verifier dengan threading untuk non-blocking"""
    
    def __init__(self, api_key, api_url):
        self.api_key = api_key
        self.api_url = api_url
        self.request_queue = Queue(maxsize=2)  # Smaller queue
        self.result_queue = Queue()
        self.running = False
        self.worker_thread = None
        
        self.verified_count = 0
        self.rejected_count = 0
        self.error_count = 0
        self.total_requests = 0
        self.avg_response_time = 0
    
    def start(self):
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()
        print("✅ Gemini async worker started (non-blocking mode)")
    
    def stop(self):
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=2)
    
    def _worker_loop(self):
        while self.running:
            try:
                req_id, frame_bgr, yolo_conf = self.request_queue.get(timeout=0.5)
                
                start_time = time.time()
                
                # Process with error handling
                try:
                    result = self._verify_fire(frame_bgr, yolo_conf)
                except Exception as verify_error:
                    print(f"   ⚠️  Verify error: {verify_error}")
                    result = {"status": "error", "reason": str(verify_error)[:100]}
                
                response_time = time.time() - start_time
                
                self.avg_response_time = (self.avg_response_time * self.total_requests + response_time) / (self.total_requests + 1)
                self.total_requests += 1
                
                result["response_time"] = response_time
                self.result_queue.put((req_id, result))
                
            except Empty:
                continue
            except Exception as e:
                print(f"   ⚠️  Worker error: {e}")
                time.sleep(0.1)
    
    def _verify_fire(self, frame_bgr, yolo_conf):
        try:
            h, w = frame_bgr.shape[:2]
            
            # SIMPLIFIED: Skip enhancement untuk speed (uncomment if needed)
            # lab = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2LAB)
            # l, a, b = cv2.split(lab)
            # clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            # l = clahe.apply(l)
            # enhanced = cv2.merge([l, a, b])
            # frame_bgr = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
            
            # Skip sharpening untuk speed
            # kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            # frame_bgr = cv2.filter2D(frame_bgr, -1, kernel)
            
            # Resize aggressively untuk speed
            if w > 400 or h > 400:
                scale = min(400/w, 400/h)
                frame_bgr = cv2.resize(frame_bgr, (int(w*scale), int(h*scale)), 
                                       interpolation=cv2.INTER_LINEAR)
            
            # Encode with lower quality untuk speed
            ok, jpg = cv2.imencode(".jpg", frame_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 75])
            if not ok:
                return {"status": "error", "reason": "Encode failed"}
            
            img_b64 = base64.b64encode(jpg.tobytes()).decode('utf-8')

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
                    "temperature": 0.3,  # Lower untuk faster
                    "maxOutputTokens": 200,  # Reduced untuk faster
                    "responseMimeType": "application/json"
                }
            }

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
            
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            data = json.loads(text)
            
            is_fire = bool(data.get("is_fire", False))
            score = float(data.get("score", 0.0))
            reason = str(data.get("reason", ""))[:150]
            
            if is_fire and score >= 0.40:
                self.verified_count += 1
                return {"status": "verified", "score": score, "reason": reason}
            else:
                self.rejected_count += 1
                return {"status": "rejected", "score": score, "reason": reason}
                
        except Exception as e:
            self.error_count += 1
            return {"status": "error", "reason": str(e)[:100]}
    
    def submit_verification(self, req_id, frame_bgr, yolo_conf):
        try:
            self.request_queue.put_nowait((req_id, frame_bgr.copy(), yolo_conf))
            return True
        except:
            return False
    
    def get_result(self):
        try:
            return self.result_queue.get_nowait()
        except Empty:
            return None, None

# ============================================================================
# MAIN SYSTEM
# ============================================================================

# Load YOLO
print("📦 Loading YOLO model...")
model = YOLO(MODEL_PATH)
print("✅ YOLO loaded!")

# Test Gemini
print(f"🤖 Initializing Gemini AI ({GEMINI_MODEL})...")
print("🔍 Testing Gemini API connection...")

try:
    test_response = requests.post(
        GEMINI_API_URL,
        headers={
            "Content-Type": "application/json",
            "X-goog-api-key": GEMINI_API_KEY
        },
        json={"contents": [{"parts": [{"text": "Hello"}]}]},
        timeout=10
    )
    
    if test_response.status_code == 200:
        print(f"✅ Gemini {GEMINI_MODEL} ready! (REST API)")
        use_gemini = True
        gemini_verifier = GeminiVerifier(GEMINI_API_KEY, GEMINI_API_URL)
        gemini_verifier.start()
    else:
        print(f"⚠️  Gemini test failed - using YOLO only")
        use_gemini = False
        gemini_verifier = None
except Exception as e:
    print(f"⚠️  Gemini error: {e} - using YOLO only")
    use_gemini = False
    gemini_verifier = None

print()

# Get ESP32-CAM IP
print("="*80)
print("ESP32-CAM CONNECTION")
print("="*80)
print("Enter ESP32-CAM IP address (from Arduino Serial Monitor)")
print("Example: 10.148.218.219")
print()

esp32_ip = input("ESP32-CAM IP: ").strip()

if not esp32_ip:
    print("❌ No IP provided!")
    exit(1)

stream_url = f"http://{esp32_ip}:81/stream"

print()
print(f"📡 Stream URL: {stream_url}")
print(f"🔍 Testing connection...")

# Test stream
try:
    test_stream = urllib.request.urlopen(stream_url, timeout=5)
    test_stream.close()
    print("✅ Stream accessible!")
except Exception as e:
    print(f"❌ Cannot access stream: {e}")
    print()
    print("Troubleshooting:")
    print("1. Check ESP32-CAM is powered on")
    print("2. Verify IP address is correct")
    print("3. Make sure port 81 is accessible")
    print("4. Try opening in browser: " + stream_url)
    exit(1)

print()
print("="*80)
print("DETECTION SETTINGS")
print("="*80)
print(f"YOLO Confidence: {CONF_THRESHOLD}")
print(f"Gemini Verification: {'ENABLED (ASYNC)' if use_gemini else 'DISABLED'}")
print(f"Gemini Score Threshold: {GEMINI_SCORE_THRESHOLD} (HIGH SENSITIVITY)")
print(f"Gemini Cooldown: {GEMINI_COOLDOWN} seconds")
print()
print("="*80)
print("DETECTION ACTIVE - Press 'q' to quit")
print("="*80)
print()

# Detection variables
pending_verifications = {}
next_req_id = 0
last_gemini_time = 0
yolo_count = 0
gemini_verified = 0
gemini_rejected = 0
fps = 0
frame_count = 0
start_time = time.time()
frame_skip_counter = 0  # Frame skipping untuk performance

# Latest detection results (persistent across frames)
latest_detections = []
last_detection_time = time.time()

# Connection loop with auto-reconnect
reconnect_count = 0
connection_start = time.time()

while reconnect_count < MAX_RECONNECT_ATTEMPTS:
    try:
        if reconnect_count > 0:
            print(f"\n🔄 Reconnecting... (attempt {reconnect_count + 1})")
            time.sleep(RECONNECT_DELAY)
        
        # Open stream with timeout
        print(f"🔌 Opening stream: {stream_url}")
        stream = urllib.request.urlopen(stream_url, timeout=STREAM_TIMEOUT)
        bytes_data = b''
        
        if reconnect_count == 0:
            print(f"✅ Stream opened! Reading frames...")
            print(f"⚡ Performance mode: Processing every {PROCESS_EVERY_N_FRAMES} frames")
            print()
        else:
            print(f"✅ Reconnected successfully!")
            reconnect_count = 0  # Reset counter on success
        
        # Reset stats on first connect
        if connection_start is None:
            connection_start = time.time()
        
        while True:
            try:
                # Read stream with timeout handling
                chunk = stream.read(CHUNK_SIZE)
                if not chunk:
                    print("⚠️  Stream ended (no data)")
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
                    
                    if frame is None:
                        continue
                    
                    frame_count += 1
                    frame_skip_counter += 1
                    
                    # Frame skipping untuk performance
                    should_process = (frame_skip_counter >= PROCESS_EVERY_N_FRAMES)
                    if should_process:
                        frame_skip_counter = 0
                    
                    # Process Gemini results (ALWAYS check, even on skipped frames)
                    if gemini_verifier:
                        req_id, result = gemini_verifier.get_result()
                        if req_id is not None and req_id in pending_verifications:
                            det_info = pending_verifications[req_id]
                            
                            if result and result["status"] == "verified":
                                gemini_verified += 1
                                det_info["is_verified"] = True
                                det_info["gemini_score"] = result["score"]
                                print(f"✅ Gemini VERIFIED: {result['score']:.2f} - {result['reason']}")
                                
                                # Update latest_detections
                                for det in latest_detections:
                                    if det.get("req_id") == req_id:
                                        det["is_verified"] = True
                                        det["gemini_score"] = result["score"]
                                        det["show"] = True
                                        
                            elif result and result["status"] == "rejected":
                                gemini_rejected += 1
                                det_info["show"] = False
                                print(f"❌ Gemini REJECTED: {result['score']:.2f} - {result['reason']}")
                                
                                # Remove from latest_detections
                                latest_detections = [d for d in latest_detections if d.get("req_id") != req_id]
                            else:
                                print(f"⚠️  Gemini ERROR: {result.get('reason', 'Unknown')}")
                            
                            del pending_verifications[req_id]
                    
                    # YOLO detection (ONLY on processed frames)
                    if should_process:
                        results = model(frame, conf=CONF_THRESHOLD, verbose=False)
                        
                        current_detections = []
                        
                        for r in results:
                            for box in r.boxes:
                                conf = float(box.conf[0])
                                bbox = [int(v) for v in box.xyxy[0].tolist()]
                                x1, y1, x2, y2 = bbox
                                
                                area = (x2 - x1) * (y2 - y1)
                                if area < MIN_AREA:
                                    continue
                                
                                yolo_count += 1
                                
                                det_info = {
                                    "bbox": bbox,
                                    "conf": conf,
                                    "is_verified": False,
                                    "gemini_score": 0.0,
                                    "show": True,
                                    "submitted_to_gemini": False,
                                    "req_id": None
                                }
                                
                                # Submit to Gemini
                                if gemini_verifier:
                                    current_time = time.time()
                                    if current_time - last_gemini_time > GEMINI_COOLDOWN:
                                        roi = frame[y1:y2, x1:x2]
                                        if roi.size > 0:
                                            if gemini_verifier.submit_verification(next_req_id, roi, conf):
                                                pending_verifications[next_req_id] = det_info
                                                det_info["submitted_to_gemini"] = True
                                                det_info["req_id"] = next_req_id
                                                last_gemini_time = current_time
                                                next_req_id += 1
                                                print(f"📤 Submitted to Gemini (YOLO: {conf:.2f}, pending: {len(pending_verifications)})")
                                
                                current_detections.append(det_info)
                        
                        # Update latest detections
                        latest_detections = current_detections
                        last_detection_time = time.time()
                    
                    else:
                        # Use cached detections from previous frame
                        current_detections = latest_detections
                    
                    # Optional: Scale down display untuk better FPS
                    if DISPLAY_SCALE != 1.0:
                        h, w = frame.shape[:2]
                        frame = cv2.resize(frame, (int(w*DISPLAY_SCALE), int(h*DISPLAY_SCALE)))
                    
                    # Draw detections (scale bbox if needed)
                    for det in current_detections:
                        if not det["show"]:
                            continue
                        
                        x1, y1, x2, y2 = det["bbox"]
                        
                        # Scale bbox if display is scaled
                        if DISPLAY_SCALE != 1.0:
                            x1 = int(x1 * DISPLAY_SCALE)
                            y1 = int(y1 * DISPLAY_SCALE)
                            x2 = int(x2 * DISPLAY_SCALE)
                            y2 = int(y2 * DISPLAY_SCALE)
                        
                        if det["is_verified"]:
                            label = f"VERIFIED ({det['gemini_score']:.2f})"
                            color = (0, 255, 0)
                            thick = 3
                        elif det["submitted_to_gemini"]:
                            label = f"FIRE {det['conf']:.2f} (wait...)"
                            color = (0, 165, 255)
                            thick = 2
                        else:
                            label = f"FIRE {det['conf']:.2f}"
                            color = (0, 255, 255)
                            thick = 2
                        
                        cv2.rectangle(frame, (x1, y1), (x2, y2), color, thick)
                        
                        # Smaller text untuk better performance
                        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                        cv2.rectangle(frame, (x1, y1 - th - 8), (x1 + tw + 8, y1), color, -1)
                        cv2.putText(frame, label, (x1 + 4, y1 - 4),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                    
                    # Info panel (simpler untuk better performance)
                    h, w = frame.shape[:2]
                    cv2.rectangle(frame, (0, 0), (w, 120), (0, 0, 0), -1)
                    
                    cv2.putText(frame, f"ESP32: {esp32_ip}", (10, 22),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                    
                    # FPS calculation
                    elapsed = time.time() - start_time
                    if elapsed > 1.0:
                        fps = frame_count / elapsed
                        frame_count = 0
                        start_time = time.time()
                    
                    # Compact info
                    info = f"Det:{yolo_count} | OK:{gemini_verified} | X:{gemini_rejected} | FPS:{fps:.0f}"
                    cv2.putText(frame, info, (10, 45),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
                    
                    mode_color = (0, 255, 0) if gemini_verifier else (0, 140, 255)
                    mode = f"Gemini: {'ON' if gemini_verifier else 'OFF'} | Queue:{len(pending_verifications)}"
                    cv2.putText(frame, mode, (10, 68),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.45, mode_color, 1)
                    
                    # Performance indicator
                    proc_mode = f"Mode: Every {PROCESS_EVERY_N_FRAMES} frames | Scale: {DISPLAY_SCALE:.1f}x"
                    cv2.putText(frame, proc_mode, (10, 91),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
                    
                    # Accuracy
                    if yolo_count > 0 and gemini_verifier:
                        accuracy = (gemini_verified / yolo_count * 100)
                        acc_text = f"Accuracy: {accuracy:.0f}%"
                        cv2.putText(frame, acc_text, (10, 110),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (100, 200, 255), 1)
                    
                    # Show frame with minimal wait (1ms untuk maximum FPS)
                    cv2.imshow(f"ESP32-CAM [{esp32_ip}]", frame)
                    
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q'):
                        break
                    elif key == ord('+'):
                        # Increase processing frequency
                        PROCESS_EVERY_N_FRAMES = max(1, PROCESS_EVERY_N_FRAMES - 1)
                        print(f"⚡ Processing every {PROCESS_EVERY_N_FRAMES} frames")
                    elif key == ord('-'):
                        # Decrease processing frequency  
                        PROCESS_EVERY_N_FRAMES = min(10, PROCESS_EVERY_N_FRAMES + 1)
                        print(f"⚡ Processing every {PROCESS_EVERY_N_FRAMES} frames")
            
            except socket.timeout:
                print("⚠️  Stream read timeout")
                break
            except Exception as read_error:
                print(f"⚠️  Frame read error: {read_error}")
                time.sleep(0.1)
                continue
        
        # Close stream before reconnect
        try:
            stream.close()
        except:
            pass
        
    except urllib.error.URLError as url_error:
        print(f"❌ Connection error: {url_error}")
        reconnect_count += 1
        if reconnect_count >= MAX_RECONNECT_ATTEMPTS:
            print("❌ Max reconnect attempts reached!")
            break
    except socket.timeout:
        print(f"❌ Connection timeout")
        reconnect_count += 1
        if reconnect_count >= MAX_RECONNECT_ATTEMPTS:
            print("❌ Max reconnect attempts reached!")
            break
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
        break
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        reconnect_count += 1
        if reconnect_count >= MAX_RECONNECT_ATTEMPTS:
            print("❌ Max reconnect attempts reached!")
            break

# Cleanup
print("\n🛑 Shutting down...")
if gemini_verifier:
    print("🛑 Stopping Gemini worker...")
    gemini_verifier.stop()

cv2.destroyAllWindows()

# Calculate total uptime
total_uptime = int(time.time() - connection_start) if connection_start else 0

print("\n" + "="*80)
print("📊 FINAL STATS")
print("="*80)
print(f"YOLO Detections: {yolo_count}")
if gemini_verifier:
    print(f"Gemini Verified: {gemini_verified}")
    print(f"Gemini Rejected: {gemini_rejected}")
    print(f"Gemini Errors: {gemini_verifier.error_count}")
    if yolo_count > 0:
        accuracy = (gemini_verified / yolo_count * 100)
        print(f"Accuracy (after Gemini): {accuracy:.1f}%")
print(f"Total Frames: {frame_count}")
print(f"Total Uptime: {total_uptime}s ({total_uptime//60}m {total_uptime%60}s)")
if reconnect_count > 0:
    print(f"Reconnections: {reconnect_count}")
    print("\n✅ Detection completed")
