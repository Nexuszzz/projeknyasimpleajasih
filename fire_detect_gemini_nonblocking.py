"""
🔥 FIRE DETECTION - YOLO + GEMINI 2.5 FLASH (NON-BLOCKING)
Fixed: Webcam freeze issue during Gemini verification
Using threading for async Gemini API calls
"""

import cv2
import numpy as np
from ultralytics import YOLO
from datetime import datetime
import time
import os
import requests
import json
import base64
import threading
from queue import Queue, Empty
from collections import deque

# Configuration
GEMINI_API_KEY = "AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw"
MODEL_PATH = "fire_training/fire_yolov8n_best.pt"
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

print("\n" + "="*80)
print("🔥 FIRE DETECTION - YOLO + GEMINI 2.5 FLASH (NON-BLOCKING)")
print("="*80)
print()

# Initialize YOLO
print("📦 Loading YOLO model...")
model = YOLO(MODEL_PATH)
print("✅ YOLO loaded!")

# Test Gemini API
print("🤖 Testing Gemini 2.5 Flash API...")
use_gemini = False
try:
    test_data = {
        "contents": [{
            "parts": [{"text": "Hello, respond with 'OK' if you work"}]
        }]
    }
    headers = {
        "x-goog-api-key": GEMINI_API_KEY,
        "Content-Type": "application/json"
    }
    response = requests.post(GEMINI_API_URL, headers=headers, json=test_data, timeout=5)
    if response.status_code == 200:
        use_gemini = True
        print("✅ Gemini 2.5 Flash API ready!")
    else:
        print(f"⚠️  Gemini API test failed: {response.status_code}")
        use_gemini = False
except Exception as e:
    print(f"⚠️  Gemini API error: {e}")
    use_gemini = False

print()
print("="*80)
print("DETECTION SETTINGS")
print("="*80)
print(f"YOLO Confidence: 0.20")
print(f"Gemini Verification: {'ENABLED (NON-BLOCKING)' if use_gemini else 'DISABLED'}")
print(f"Gemini Cooldown: 2 seconds (rate limiting)")
print()

# ==================== GEMINI VERIFICATION (BACKGROUND THREAD) ====================

class GeminiVerifier:
    def __init__(self):
        self.request_queue = Queue(maxsize=3)  # Max 3 pending requests
        self.result_queue = Queue()
        self.worker_thread = None
        self.running = False
        self.pending_requests = {}  # Track pending requests by ID
        
    def start(self):
        """Start background worker thread"""
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()
        print("🔄 Gemini background worker started (non-blocking)")
    
    def stop(self):
        """Stop background worker"""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=2)
    
    def _worker(self):
        """Background worker thread for Gemini API calls"""
        while self.running:
            try:
                # Get request from queue (block up to 0.5s)
                request_id, frame_roi = self.request_queue.get(timeout=0.5)
                
                # Process verification
                result = self._verify_fire(frame_roi)
                
                # Put result in result queue
                self.result_queue.put((request_id, result))
                
            except Empty:
                continue
            except Exception as e:
                print(f"⚠️  Worker error: {e}")
    
    def _verify_fire(self, frame_roi):
        """Actual Gemini API call (runs in background thread)"""
        try:
            # Resize ROI untuk kualitas optimal
            h, w = frame_roi.shape[:2]
            max_size = 512
            
            if w > max_size or h > max_size:
                scale = min(max_size / w, max_size / h)
                new_w = int(w * scale)
                new_h = int(h * scale)
                frame_roi = cv2.resize(frame_roi, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
            elif w < 128 or h < 128:
                scale = max(128 / w, 128 / h)
                new_w = int(w * scale)
                new_h = int(h * scale)
                frame_roi = cv2.resize(frame_roi, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
            
            # Sharpen
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            frame_roi = cv2.filter2D(frame_roi, -1, kernel)
            
            # Encode
            _, buffer = cv2.imencode('.jpg', frame_roi, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
            image_base64 = base64.b64encode(buffer).decode('utf-8')
            
            if len(image_base64) > 1_000_000:
                _, buffer = cv2.imencode('.jpg', frame_roi, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
                image_base64 = base64.b64encode(buffer).decode('utf-8')
            
            # Prompt
            prompt = """Analyze this image for FIRE DETECTION.

Determine if there is REAL FIRE (actual flames/burning):
- Look for: flame shape, flickering pattern, orange/yellow glow, heat effects, smoke
- Reject: solid orange objects, static lights, screens, reflections

Respond ONLY with JSON:
{
  "is_fire": true/false,
  "confidence": 0.0-1.0,
  "reason": "brief explanation"
}

Guidelines:
- is_fire=true: Clear flames, burning, fire characteristics
- is_fire=false: Static objects, lamps, screens, no fire features
- confidence: 0.7+ for clear fire, 0.3-0.7 for uncertain, <0.3 for clearly not fire

Note: Image may be slightly blurry from motion/zoom, focus on fire characteristics not image quality."""
            
            # Payload
            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": "image/jpeg",
                                "data": image_base64
                            }
                        }
                    ]
                }]
            }
            
            headers = {
                "x-goog-api-key": GEMINI_API_KEY,
                "Content-Type": "application/json"
            }
            
            # Call API with retry
            max_retries = 2
            timeout = 30
            
            for attempt in range(max_retries):
                try:
                    response = requests.post(GEMINI_API_URL, headers=headers, json=payload, timeout=timeout)
                    break
                except requests.exceptions.Timeout:
                    if attempt < max_retries - 1:
                        time.sleep(1)
                        continue
                    else:
                        return {"status": "error", "reason": "Timeout after retries"}
                except Exception as e:
                    return {"status": "error", "reason": str(e)[:50]}
            
            if response.status_code == 200:
                result = response.json()
                
                if "candidates" in result and len(result["candidates"]) > 0:
                    text = result["candidates"][0]["content"]["parts"][0]["text"]
                    
                    try:
                        if "```json" in text:
                            text = text.split("```json")[1].split("```")[0].strip()
                        elif "```" in text:
                            text = text.split("```")[1].split("```")[0].strip()
                        
                        data = json.loads(text)
                        is_fire = data.get("is_fire", False)
                        confidence = data.get("confidence", 0.0)
                        reason = data.get("reason", "")
                        
                        # Apply threshold
                        if is_fire and confidence >= 0.60:
                            return {"status": "verified", "confidence": confidence, "reason": reason}
                        else:
                            return {"status": "rejected", "confidence": confidence, "reason": reason}
                    
                    except json.JSONDecodeError:
                        text_upper = text.upper()
                        if 'FIRE' in text_upper and 'NOT' not in text_upper:
                            return {"status": "verified", "confidence": 0.70, "reason": text[:100]}
                        else:
                            return {"status": "rejected", "confidence": 0.30, "reason": text[:100]}
                else:
                    return {"status": "error", "reason": "No response"}
            else:
                return {"status": "error", "reason": f"API Error {response.status_code}"}
        
        except Exception as e:
            return {"status": "error", "reason": str(e)[:50]}
    
    def submit_request(self, request_id, frame_roi):
        """Submit verification request (non-blocking)"""
        try:
            # Try to put in queue without blocking
            self.request_queue.put_nowait((request_id, frame_roi))
            self.pending_requests[request_id] = time.time()
            return True
        except:
            # Queue full, skip this request
            return False
    
    def get_result(self):
        """Get verification result if available (non-blocking)"""
        try:
            request_id, result = self.result_queue.get_nowait()
            if request_id in self.pending_requests:
                del self.pending_requests[request_id]
            return request_id, result
        except Empty:
            return None, None

# Initialize Gemini verifier
gemini_verifier = None
if use_gemini:
    gemini_verifier = GeminiVerifier()
    gemini_verifier.start()

# Stats
yolo_count = 0
gemini_verified = 0
gemini_rejected = 0
gemini_pending = 0
last_gemini_time = 0
next_request_id = 0

# Pending detections (waiting for Gemini result)
pending_detections = {}  # request_id -> detection_info

# Open webcam
print("📹 Opening webcam...")
for attempt in range(3):
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if cap.isOpened():
        break
    time.sleep(0.5)
    cap.release()

if not cap.isOpened():
    print("❌ Cannot open webcam!")
    exit(1)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
print("✅ Webcam opened!")

print()
print("="*80)
print("DETECTION ACTIVE - Press 'q' to quit")
print("="*80)
print("ℹ️  Gemini verification runs in background (webcam won't freeze!)")
print()

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️  Failed to grab frame")
            break
        
        display_frame = frame.copy()
        
        # Check for Gemini results (non-blocking)
        if gemini_verifier:
            request_id, result = gemini_verifier.get_result()
            if request_id is not None and request_id in pending_detections:
                det_info = pending_detections[request_id]
                gemini_pending -= 1
                
                if result["status"] == "verified":
                    gemini_verified += 1
                    print(f"   ✅ VERIFIED: Conf:{result['confidence']:.2f} - {result['reason']}")
                    # Update detection info
                    det_info["verified"] = True
                    det_info["gemini_result"] = result
                elif result["status"] == "rejected":
                    gemini_rejected += 1
                    print(f"   ❌ REJECTED: Conf:{result['confidence']:.2f} - {result['reason']}")
                    # Mark as rejected
                    det_info["rejected"] = True
                else:
                    print(f"   ⚠️  ERROR: {result['reason']}")
        
        # YOLO detection
        results = model(frame, conf=0.20, verbose=False)
        
        current_detections = []
        
        for r in results:
            for box in r.boxes:
                yolo_count += 1
                conf = float(box.conf[0])
                bbox = [int(v) for v in box.xyxy[0].tolist()]
                x1, y1, x2, y2 = bbox
                
                # Area check
                area = (x2 - x1) * (y2 - y1)
                if area < 100:
                    continue
                
                detection_info = {
                    "bbox": bbox,
                    "conf": conf,
                    "verified": False,
                    "rejected": False,
                    "pending": False,
                    "gemini_result": None
                }
                
                # Submit to Gemini if enabled and not in cooldown
                if use_gemini and gemini_verifier:
                    current_time = time.time()
                    if current_time - last_gemini_time > 2.0:
                        roi = frame[y1:y2, x1:x2]
                        if roi.size > 0:
                            roi_h, roi_w = roi.shape[:2]
                            request_id = next_request_id
                            next_request_id += 1
                            
                            if gemini_verifier.submit_request(request_id, roi):
                                last_gemini_time = current_time
                                gemini_pending += 1
                                detection_info["pending"] = True
                                pending_detections[request_id] = detection_info
                                print(f"🔄 Submitted to Gemini (ID:{request_id}, YOLO:{conf:.2f}, ROI:{roi_w}x{roi_h}) [Non-blocking]")
                
                current_detections.append(detection_info)
        
        # Draw all detections
        for det in current_detections:
            x1, y1, x2, y2 = det["bbox"]
            
            if det["rejected"]:
                continue  # Don't show rejected
            
            if det["verified"]:
                # Verified by Gemini
                label = "🔥 REAL FIRE (Gemini)"
                color = (0, 255, 0)  # Green
                thick = 4
            elif det["pending"]:
                # Pending verification
                label = f"FIRE {det['conf']:.2f} (Verifying...)"
                color = (0, 255, 255)  # Yellow
                thick = 2
            else:
                # YOLO only
                label = f"FIRE {det['conf']:.2f}"
                color = (0, 165, 255)  # Orange
                thick = 2
            
            cv2.rectangle(display_frame, (x1, y1), (x2, y2), color, thick)
            
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(display_frame, (x1, y1 - th - 10), (x1 + tw + 10, y1), color, -1)
            cv2.putText(display_frame, label, (x1 + 5, y1 - 6),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Info overlay
        cv2.rectangle(display_frame, (0, 0), (640, 90), (0, 0, 0), -1)
        
        info1 = f"YOLO: {yolo_count} | Verified: {gemini_verified} | Rejected: {gemini_rejected}"
        cv2.putText(display_frame, info1, (10, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        info2 = f"Pending: {gemini_pending} | Mode: {'NON-BLOCKING' if use_gemini else 'YOLO-ONLY'}"
        cv2.putText(display_frame, info2, (10, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0) if use_gemini else (0, 140, 255), 1)
        
        cv2.putText(display_frame, "Press 'q' to quit", (10, 75),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        cv2.imshow("Fire Detection - Non-Blocking", display_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\n⚠️  Interrupted")

finally:
    if gemini_verifier:
        gemini_verifier.stop()
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n" + "="*80)
    print("📊 FINAL STATS")
    print("="*80)
    print(f"YOLO Detections: {yolo_count}")
    if use_gemini:
        print(f"Gemini Verified: {gemini_verified}")
        print(f"Gemini Rejected: {gemini_rejected}")
        if yolo_count > 0:
            accuracy = (gemini_verified / yolo_count * 100)
            print(f"Accuracy (after Gemini): {accuracy:.1f}%")
    print("\n✅ Detection completed")
