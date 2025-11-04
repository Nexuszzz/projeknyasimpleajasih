"""
🔥 FIRE DETECTION WITH GEMINI 2.0 FLASH - REST API VERSION (OPTIMIZED)
Using REST API with async threading for smooth FPS
"""

import cv2
import numpy as np
from ultralytics import YOLO
from datetime import datetime
import time
import os
import json
import requests
import base64
import threading
from queue import Queue, Empty
from collections import deque

print("\n" + "="*80)
print("🔥 FIRE DETECTION - YOLO + GEMINI 2.0 FLASH (ASYNC OPTIMIZED)")
print("="*80)
print()

# Configuration
GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY", "AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw")
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
MODEL_PATH = "fire_training/fire_yolov8n_best.pt"

# Load YOLO
print("📦 Loading YOLO model...")
model = YOLO(MODEL_PATH)
print("✅ YOLO loaded!")

# Initialize Gemini with REST API
print(f"🤖 Initializing Gemini AI ({GEMINI_MODEL})...")
try:
    # Test connection with simple request
    print("🔍 Testing Gemini API connection...")
    test_payload = {
        "contents": [{
            "parts": [{"text": "Hello"}]
        }]
    }
    
    test_response = requests.post(
        GEMINI_API_URL,
        headers={
            "Content-Type": "application/json",
            "X-goog-api-key": GEMINI_API_KEY
        },
        json=test_payload,
        timeout=10
    )
    
    if test_response.status_code == 200:
        print(f"✅ Gemini {GEMINI_MODEL} ready! (REST API)")
        use_gemini = True
    else:
        print(f"⚠️  API test failed: HTTP {test_response.status_code}")
        print(f"   Response: {test_response.text[:200]}")
        print("   Continuing with YOLO-only mode")
        use_gemini = False

except Exception as e:
    print(f"⚠️  Gemini initialization error: {e}")
    print("   Continuing with YOLO-only mode")
    use_gemini = False

print()

class GeminiVerifier:
    """Async Gemini verifier dengan threading untuk non-blocking"""
    
    def __init__(self, api_key, api_url):
        self.api_key = api_key
        self.api_url = api_url
        self.request_queue = Queue(maxsize=3)  # Max 3 pending requests
        self.result_queue = Queue()
        self.running = False
        self.worker_thread = None
        
        # Stats
        self.verified_count = 0
        self.rejected_count = 0
        self.error_count = 0
    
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
                req_id, frame_bgr, yolo_conf = self.request_queue.get(timeout=0.5)
                
                # Process verification
                result = self._verify_fire(frame_bgr, yolo_conf)
                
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
                    "temperature": 0.4,  # Higher untuk less conservative
                    "maxOutputTokens": 300,  # More tokens untuk detailed reasoning
                    "responseMimeType": "application/json"
                }
            }

            # Call API dengan shorter timeout
            response = requests.post(
                self.api_url,
                headers={
                    "Content-Type": "application/json",
                    "X-goog-api-key": self.api_key
                },
                json=payload,
                timeout=20  # Reduced dari 30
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
            
            # Lower threshold untuk better detection (0.40 dari 0.60)
            # Prioritize sensitivity over false negatives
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
        """Submit verification request (non-blocking)"""
        try:
            self.request_queue.put_nowait((req_id, frame_bgr.copy(), yolo_conf))
            return True
        except:
            return False  # Queue full
    
    def get_result(self):
        """Get verification result if available (non-blocking)"""
        try:
            return self.result_queue.get_nowait()
        except Empty:
            return None, None


def gemini_verify_frame(frame_bgr, yolo_conf: float):
    """
    DEPRECATED - kept for compatibility
    Use GeminiVerifier class instead for async operation
    """
    pass

# Detection parameters
CONF_THRESHOLD = 0.20  # Lower untuk catch more fire candidates
MIN_AREA = 100  # Lower untuk detect smaller flames
GEMINI_COOLDOWN = 1.5  # Reduced dari 2.0
GEMINI_SCORE_THRESHOLD = 0.40  # Lower threshold - better detect real fire

# Stats
yolo_count = 0
gemini_verified = 0
gemini_rejected = 0
pending_verifications = {}  # Track pending Gemini requests
next_req_id = 0
last_gemini_time = 0
fps = 0
frame_count = 0
start_time = time.time()

# Open webcam
print("="*80)
print("DETECTION SETTINGS")
print("="*80)
print(f"YOLO Confidence: {CONF_THRESHOLD}")
print(f"Gemini Verification: {'ENABLED (ASYNC)' if use_gemini else 'DISABLED'}")
print(f"Gemini Score Threshold: {GEMINI_SCORE_THRESHOLD}")
print(f"Gemini Cooldown: {GEMINI_COOLDOWN} seconds")
print()

# Initialize Gemini async verifier
gemini_verifier = None
if use_gemini:
    gemini_verifier = GeminiVerifier(GEMINI_API_KEY, GEMINI_API_URL)
    gemini_verifier.start()
    print()

print("📹 Opening webcam...")
cap = None

for cam_id in [0, 1, 2]:
    print(f"   Trying camera {cam_id}...")
    temp_cap = cv2.VideoCapture(cam_id, cv2.CAP_DSHOW)
    
    if temp_cap.isOpened():
        ret, test_frame = temp_cap.read()
        if ret:
            cap = temp_cap
            print(f"   ✅ Camera {cam_id} opened!")
            break
        else:
            temp_cap.release()

if cap is None:
    print("❌ Cannot open webcam!")
    exit(1)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

print()
print("="*80)
print("DETECTION ACTIVE - Press 'q' to quit")
print("="*80)
print()

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        
        frame_count += 1
        
        # Process pending Gemini results (non-blocking)
        if gemini_verifier:
            req_id, result = gemini_verifier.get_result()
            if req_id is not None and req_id in pending_verifications:
                det_info = pending_verifications[req_id]
                
                if result and result["status"] == "verified":
                    gemini_verified += 1
                    det_info["is_verified"] = True
                    det_info["gemini_score"] = result["score"]
                    print(f"✅ Gemini VERIFIED: {result['score']:.2f} - {result['reason']}")
                elif result and result["status"] == "rejected":
                    gemini_rejected += 1
                    det_info["show"] = False  # Hide rejected
                    print(f"❌ Gemini REJECTED: {result['score']:.2f} - {result['reason']}")
                else:
                    print(f"⚠️  Gemini ERROR: {result.get('reason', 'Unknown')}")
                
                # Remove from pending
                del pending_verifications[req_id]
        
        # YOLO detection
        results = model(frame, conf=CONF_THRESHOLD, verbose=False)
        
        current_detections = []
        
        for r in results:
            for box in r.boxes:
                conf = float(box.conf[0])
                bbox = [int(v) for v in box.xyxy[0].tolist()]
                x1, y1, x2, y2 = bbox
                
                # Area check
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
                    "submitted_to_gemini": False
                }
                
                # Submit to Gemini (async, non-blocking)
                if gemini_verifier:
                    current_time = time.time()
                    if current_time - last_gemini_time > GEMINI_COOLDOWN:
                        roi = frame[y1:y2, x1:x2]
                        if roi.size > 0:
                            # Submit request (non-blocking)
                            if gemini_verifier.submit_verification(next_req_id, roi, conf):
                                pending_verifications[next_req_id] = det_info
                                det_info["submitted_to_gemini"] = True
                                last_gemini_time = current_time
                                next_req_id += 1
                                print(f"📤 Submitted to Gemini (YOLO: {conf:.2f}, pending: {len(pending_verifications)})")
                
                current_detections.append(det_info)
        
        # Draw detections
        for det in current_detections:
            if not det["show"]:
                continue
            
            x1, y1, x2, y2 = det["bbox"]
            
            if det["is_verified"]:
                # Gemini verified - green
                label = f"🔥 VERIFIED ({det['gemini_score']:.2f})"
                color = (0, 255, 0)
                thick = 4
            elif det["submitted_to_gemini"]:
                # Waiting for Gemini - orange
                label = f"FIRE {det['conf']:.2f} (verifying...)"
                color = (0, 165, 255)
                thick = 2
            else:
                # YOLO only - yellow
                label = f"FIRE {det['conf']:.2f}"
                color = (0, 255, 255)
                thick = 2
            
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, thick)
            
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 10, y1), color, -1)
            cv2.putText(frame, label, (x1 + 5, y1 - 6),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Info panel
        cv2.rectangle(frame, (0, 0), (640, 150), (0, 0, 0), -1)
        
        cv2.putText(frame, "FIRE DETECTION - Gemini 2.0 Flash (HIGH SENSITIVITY)", (10, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
        
        # FPS
        elapsed = time.time() - start_time
        if elapsed > 1.0:
            fps = frame_count / elapsed
            frame_count = 0
            start_time = time.time()
        
        info = f"YOLO: {yolo_count} | Gemini Verified: {gemini_verified} | Rejected: {gemini_rejected}"
        cv2.putText(frame, info, (10, 55),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        mode = f"Gemini: ASYNC ({len(pending_verifications)} pending)" if gemini_verifier else "Gemini: DISABLED"
        mode_color = (0, 255, 0) if gemini_verifier else (0, 140, 255)
        cv2.putText(frame, mode, (10, 75),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, mode_color, 1)
        
        accuracy_text = f"FPS: {fps:.1f}"
        if yolo_count > 0 and gemini_verifier:
            accuracy = (gemini_verified / yolo_count * 100)
            accuracy_text += f" | Accuracy: {accuracy:.1f}%"
        cv2.putText(frame, accuracy_text, (10, 95),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Gemini stats
        if gemini_verifier:
            stats_text = f"Gemini: ✓{gemini_verifier.verified_count} ✗{gemini_verifier.rejected_count} ⚠{gemini_verifier.error_count}"
            cv2.putText(frame, stats_text, (10, 115),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 200, 255), 1)
        
        # Detection sensitivity indicator
        cv2.putText(frame, f"Threshold: {GEMINI_SCORE_THRESHOLD} (HIGH SENSITIVITY)", (10, 135),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
        
        cv2.imshow("Fire Detection - Gemini 2.0 Flash (HIGH SENSITIVITY)", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\n⚠️  Interrupted")

finally:
    # Stop Gemini worker
    if gemini_verifier:
        print("\n🛑 Stopping Gemini worker...")
        gemini_verifier.stop()
    
    if cap:
        cap.release()
    cv2.destroyAllWindows()
    
    print("\n" + "="*80)
    print("📊 FINAL STATS")
    print("="*80)
    print(f"YOLO Detections: {yolo_count}")
    if gemini_verifier:
        print(f"Gemini Verified: {gemini_verified}")
        print(f"Gemini Rejected: {gemini_rejected}")
        print(f"Gemini Errors: {gemini_verifier.error_count}")
        print(f"Pending Requests: {len(pending_verifications)}")
        if yolo_count > 0:
            accuracy = (gemini_verified / yolo_count * 100)
            print(f"Accuracy (after Gemini): {accuracy:.1f}%")
    print("\n✅ Detection completed")
