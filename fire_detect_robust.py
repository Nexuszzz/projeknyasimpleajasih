"""
🔥 FIRE DETECTION - ROBUST VERSION
With better webcam handling and error recovery
"""

import cv2
import numpy as np
from ultralytics import YOLO
from datetime import datetime
from collections import deque
import time

print("\n" + "="*80)
print("🔥 FIRE DETECTION - ROBUST VERSION")
print("="*80)
print()

# Load model
MODEL_PATH = "fire_training/fire_yolov8n_best.pt"
print(f"📦 Loading model: {MODEL_PATH}")
model = YOLO(MODEL_PATH)
print("✅ Model loaded!")
print()

# Detection parameters
CONF_THRESHOLD = 0.20
MIN_AREA = 100

# Color verification
def verify_fire_color(frame, bbox):
    """Verify fire color"""
    x1, y1, x2, y2 = bbox
    roi = frame[y1:y2, x1:x2]
    
    if roi.size == 0:
        return False, 0.0
    
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    
    # Fire colors
    lower1 = np.array([0, 70, 80])
    upper1 = np.array([15, 255, 255])
    lower2 = np.array([15, 70, 80])
    upper2 = np.array([30, 255, 255])
    
    mask = cv2.bitwise_or(
        cv2.inRange(hsv, lower1, upper1),
        cv2.inRange(hsv, lower2, upper2)
    )
    
    fire_ratio = np.count_nonzero(mask) / mask.size
    return fire_ratio >= 0.12, fire_ratio  # Lower threshold

# Open webcam with multiple attempts
print("📹 Opening webcam...")
cap = None

for cam_id in [0, 1, 2]:  # Try different camera IDs
    print(f"   Trying camera {cam_id}...")
    
    for attempt in range(3):
        temp_cap = cv2.VideoCapture(cam_id, cv2.CAP_DSHOW)  # Use DirectShow on Windows
        
        if temp_cap.isOpened():
            # Test if we can actually read
            ret, test_frame = temp_cap.read()
            if ret:
                cap = temp_cap
                print(f"   ✅ Camera {cam_id} opened successfully!")
                break
            else:
                temp_cap.release()
        
        time.sleep(0.5)
    
    if cap is not None:
        break

if cap is None:
    print("\n❌ Cannot open any webcam!")
    print("\n💡 Troubleshooting:")
    print("   1. Close all programs using webcam (Zoom, Teams, etc)")
    print("   2. Check Camera privacy settings in Windows")
    print("   3. Try restarting your computer")
    print("   4. Check if webcam works in Camera app")
    exit(1)

# Set resolution
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

# Stats
detections = 0
fps = 0
frame_count = 0
start_time = time.time()

print()
print("="*80)
print("DETECTION ACTIVE - Press 'q' to quit")
print("="*80)
print()

try:
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("⚠️  Failed to read frame, retrying...")
            time.sleep(0.1)
            continue
        
        frame_count += 1
        
        # YOLO detection
        results = model(frame, conf=CONF_THRESHOLD, verbose=False)
        
        fire_detected = False
        
        for r in results:
            for box in r.boxes:
                conf = float(box.conf[0])
                bbox = [int(v) for v in box.xyxy[0].tolist()]
                x1, y1, x2, y2 = bbox
                
                # Area check
                area = (x2 - x1) * (y2 - y1)
                if area < MIN_AREA:
                    continue
                
                # Color check
                color_ok, fire_ratio = verify_fire_color(frame, bbox)
                if not color_ok:
                    continue
                
                detections += 1
                fire_detected = True
                
                # Determine level
                if conf >= 0.50:
                    level = "HIGH"
                    color = (0, 0, 255)  # Red
                else:
                    level = "MEDIUM"
                    color = (0, 255, 255)  # Yellow
                
                # Draw
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                
                label = f"FIRE {conf:.2f}"
                cv2.putText(frame, label, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # Status
        if fire_detected:
            status = f"🔥 FIRE DETECTED!"
            status_color = (0, 0, 255)
        else:
            status = "✓ No Fire"
            status_color = (0, 255, 0)
        
        # Info panel
        cv2.rectangle(frame, (0, 0), (640, 80), (0, 0, 0), -1)
        
        cv2.putText(frame, "FIRE DETECTION", (10, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        cv2.putText(frame, status, (10, 55),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
        
        # FPS
        elapsed = time.time() - start_time
        if elapsed > 1.0:
            fps = frame_count / elapsed
            frame_count = 0
            start_time = time.time()
        
        cv2.putText(frame, f"FPS: {fps:.1f} | Total: {detections}",
                   (10, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow("Fire Detection", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\n⚠️  Interrupted")

except Exception as e:
    print(f"\n❌ Error: {e}")

finally:
    if cap is not None:
        cap.release()
    cv2.destroyAllWindows()
    print(f"\n✅ Detection completed | Total detections: {detections}")
