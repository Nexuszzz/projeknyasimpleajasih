"""
Fire Detection with Gemini AI - FIXED VERSION
"""

import cv2
import numpy as np
from ultralytics import YOLO
from datetime import datetime
from collections import deque
import time
import os
import requests
import json
import base64

# Configuration
GEMINI_API_KEY = "AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw"  # Gemini 2.5 Flash API Key
MODEL_PATH = "fire_training/fire_yolov8n_best.pt"
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

print("\n" + "="*80)
print("🔥 FIRE DETECTION - YOLO + GEMINI 2.5 FLASH VERIFICATION")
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
        print(f"   Response: {response.text[:200]}")
        print("   Continuing with YOLO-only detection...")
except Exception as e:
    print(f"⚠️  Gemini API error: {e}")
    print("   Continuing with YOLO-only detection...")

print()
print("="*80)
print("DETECTION SETTINGS")
print("="*80)
print(f"YOLO Confidence: 0.20")
print(f"Gemini Verification: {'ENABLED' if use_gemini else 'DISABLED'}")
print(f"Gemini Cooldown: 2 seconds (rate limiting)")
print()

# Gemini verification function with REST API
def verify_with_gemini(frame_roi):
    """Verify fire with Gemini 2.5 Flash using REST API"""
    try:
        # Resize ROI untuk kualitas lebih baik dan ukuran optimal
        # Target: 512x512 max (balance antara quality dan size)
        h, w = frame_roi.shape[:2]
        max_size = 512
        
        if w > max_size or h > max_size:
            # Resize proportionally
            scale = min(max_size / w, max_size / h)
            new_w = int(w * scale)
            new_h = int(h * scale)
            frame_roi = cv2.resize(frame_roi, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
        elif w < 128 or h < 128:
            # Upscale jika terlalu kecil (untuk clarity)
            scale = max(128 / w, 128 / h)
            new_w = int(w * scale)
            new_h = int(h * scale)
            frame_roi = cv2.resize(frame_roi, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
        
        # Sharpen image untuk detail lebih baik
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        frame_roi = cv2.filter2D(frame_roi, -1, kernel)
        
        # Encode to JPEG with higher quality
        _, buffer = cv2.imencode('.jpg', frame_roi, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
        image_base64 = base64.b64encode(buffer).decode('utf-8')
        
        # Check size (jika > 1MB, compress lebih)
        if len(image_base64) > 1_000_000:
            _, buffer = cv2.imencode('.jpg', frame_roi, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
            image_base64 = base64.b64encode(buffer).decode('utf-8')
        
        # Prompt untuk Gemini (balanced, not too strict)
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
        
        # Payload untuk Gemini API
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
        
        # Call Gemini API with retry mechanism
        max_retries = 2
        timeout = 30  # Increased from 10 to 30 seconds
        
        for attempt in range(max_retries):
            try:
                response = requests.post(GEMINI_API_URL, headers=headers, json=payload, timeout=timeout)
                break  # Success, exit retry loop
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    print(f"   ⏱️  Timeout, retrying... ({attempt + 1}/{max_retries})")
                    time.sleep(1)
                    continue
                else:
                    return None, "Timeout after retries"
            except Exception as e:
                return None, f"Network error: {str(e)[:50]}"
        
        if response.status_code == 200:
            result = response.json()
            
            # Extract text from response
            if "candidates" in result and len(result["candidates"]) > 0:
                text = result["candidates"][0]["content"]["parts"][0]["text"]
                
                # Try parse JSON
                try:
                    # Extract JSON from text (might have markdown formatting)
                    if "```json" in text:
                        text = text.split("```json")[1].split("```")[0].strip()
                    elif "```" in text:
                        text = text.split("```")[1].split("```")[0].strip()
                    
                    data = json.loads(text)
                    is_fire = data.get("is_fire", False)
                    confidence = data.get("confidence", 0.0)
                    reason = data.get("reason", "")
                    
                    # Apply confidence threshold (min 0.60 untuk accept as fire)
                    if is_fire and confidence >= 0.60:
                        return True, f"Conf:{confidence:.2f} - {reason}"
                    elif is_fire and confidence < 0.60:
                        # Low confidence fire → reject
                        return False, f"Conf:{confidence:.2f} (too low) - {reason}"
                    else:
                        return False, f"Conf:{confidence:.2f} - {reason}"
                
                except json.JSONDecodeError:
                    # Fallback: simple text parsing
                    text_upper = text.upper()
                    if '"IS_FIRE": TRUE' in text_upper or '"IS_FIRE":TRUE' in text_upper:
                        return True, text[:100]
                    elif 'FIRE' in text_upper and 'NOT' not in text_upper and 'NO' not in text_upper:
                        return True, text[:100]
                    else:
                        return False, text[:100]
            else:
                return None, "No response from Gemini"
        else:
            return None, f"API Error {response.status_code}: {response.text[:100]}"
    
    except Exception as e:
        print(f"⚠️  Gemini error: {e}")
        return None, str(e)

# Stats
yolo_count = 0
gemini_verified = 0
gemini_rejected = 0
last_gemini_time = 0

# Open webcam with retry
print("📹 Opening webcam...")
for attempt in range(3):
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        break
    print(f"   Attempt {attempt + 1} failed, retrying...")
    time.sleep(1)
    cap.release()

if not cap.isOpened():
    print("❌ Cannot open webcam!")
    print("   Make sure:")
    print("   1. No other program is using webcam")
    print("   2. Webcam is properly connected")
    exit(1)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
print("✅ Webcam opened!")

print()
print("="*80)
print("DETECTION ACTIVE - Press 'q' to quit")
print("="*80)
print()

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️  Failed to grab frame")
            break
        
        # YOLO detection
        results = model(frame, conf=0.20, verbose=False)
        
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
                
                # Default: show YOLO detection
                is_verified = False
                label = f"FIRE {conf:.2f}"
                color = (0, 255, 255)  # Yellow
                
                # Gemini verification (if enabled and not in cooldown)
                if use_gemini:
                    current_time = time.time()
                    if current_time - last_gemini_time > 2.0:  # 2 second cooldown
                        roi = frame[y1:y2, x1:x2]
                        if roi.size > 0:
                            last_gemini_time = current_time
                            roi_h, roi_w = roi.shape[:2]
                            print(f"🤖 Verifying with Gemini... (YOLO conf: {conf:.2f}, ROI: {roi_w}x{roi_h})")
                            
                            is_fire, reason = verify_with_gemini(roi)
                            
                            if is_fire:
                                gemini_verified += 1
                                is_verified = True
                                label = "🔥 REAL FIRE (Gemini Verified)"
                                color = (0, 255, 0)  # Green
                                print(f"   ✅ VERIFIED: {reason}")
                            elif is_fire is False:
                                gemini_rejected += 1
                                print(f"   ❌ REJECTED: {reason}")
                                continue  # Don't show this detection
                            else:
                                print(f"   ⚠️  ERROR: {reason}")
                
                # Draw detection
                thick = 4 if is_verified else 2
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, thick)
                
                (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 10, y1), color, -1)
                cv2.putText(frame, label, (x1 + 5, y1 - 6),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Info overlay
        info = f"YOLO: {yolo_count} | Gemini Verified: {gemini_verified} | Rejected: {gemini_rejected}"
        cv2.putText(frame, info, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        mode = "Gemini: ACTIVE" if use_gemini else "Gemini: DISABLED"
        cv2.putText(frame, mode, (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0) if use_gemini else (0, 140, 255), 2)
        
        cv2.imshow("Fire Detection - YOLO + Gemini", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\n⚠️  Interrupted")

finally:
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
