"""
🔥 FIRE DETECTION - PRODUCTION VERSION
Tanpa Gemini (karena API issue), tapi dengan multi-stage verification yang akurat
"""

import cv2
import numpy as np
from ultralytics import YOLO
from datetime import datetime
from collections import deque
import time

print("\n" + "="*80)
print("🔥 ACCURATE FIRE DETECTION - MULTI-STAGE VERIFICATION")
print("="*80)
print()

# Load model
MODEL_PATH = "fire_training/fire_yolov8n_best.pt"
print(f"📦 Loading model: {MODEL_PATH}")
model = YOLO(MODEL_PATH)
print("✅ Model loaded!")
print()

# Detection parameters (OPTIMIZED dari test Anda)
CONF_THRESHOLD = 0.20  # Dari test: api terdeteksi di 0.12-0.61
MIN_AREA = 100
MAX_AREA = 300000

# Multi-stage verification
HISTORY_SIZE = 15  # Track 15 frames
MIN_CONSISTENT = 8  # Need 8/15 frames
detection_history = deque(maxlen=HISTORY_SIZE)

# Color verification (HSV untuk api)
def verify_fire_color(frame, bbox):
    """Verify fire color in HSV"""
    x1, y1, x2, y2 = bbox
    roi = frame[y1:y2, x1:x2]
    
    if roi.size == 0:
        return False, 0.0
    
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    
    # Fire color ranges (RED-ORANGE-YELLOW)
    lower1 = np.array([0, 70, 80])
    upper1 = np.array([15, 255, 255])
    lower2 = np.array([15, 70, 80])
    upper2 = np.array([30, 255, 255])
    lower3 = np.array([165, 70, 80])
    upper3 = np.array([180, 255, 255])
    
    mask = cv2.bitwise_or(
        cv2.inRange(hsv, lower1, upper1),
        cv2.bitwise_or(
            cv2.inRange(hsv, lower2, upper2),
            cv2.inRange(hsv, lower3, upper3)
        )
    )
    
    fire_ratio = np.count_nonzero(mask) / mask.size
    
    # Threshold: 15% fire-colored pixels
    return fire_ratio >= 0.15, fire_ratio

# Stats
total_detections = 0
verified_detections = 0
rejected_detections = 0
fps = 0
frame_count = 0
start_time = time.time()

# Open webcam
print("📹 Opening webcam...")
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Cannot open webcam!")
    exit(1)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
print("✅ Webcam opened!")

print()
print("="*80)
print("DETECTION ACTIVE")
print("="*80)
print("Multi-stage verification:")
print("  1. YOLO detection (conf ≥ 0.20)")
print("  2. Area check (100-300000 px)")
print("  3. Fire color verification (HSV)")
print("  4. Temporal consistency (8/15 frames)")
print()
print("Press 'q' to quit")
print("="*80)
print()

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # YOLO detection
        results = model(frame, conf=CONF_THRESHOLD, verbose=False)
        
        current_detections = []
        
        for r in results:
            for box in r.boxes:
                total_detections += 1
                conf = float(box.conf[0])
                bbox = [int(v) for v in box.xyxy[0].tolist()]
                x1, y1, x2, y2 = bbox
                
                # Stage 1: Area check
                area = (x2 - x1) * (y2 - y1)
                if area < MIN_AREA or area > MAX_AREA:
                    rejected_detections += 1
                    continue
                
                # Stage 2: Color verification
                color_ok, fire_ratio = verify_fire_color(frame, bbox)
                if not color_ok:
                    rejected_detections += 1
                    continue
                
                # Stage 3: Temporal consistency
                current_detections.append(1)
                
                # Calculate confidence level
                if conf >= 0.60:
                    level = "CRITICAL"
                    color = (0, 0, 255)  # Red
                elif conf >= 0.40:
                    level = "HIGH"
                    color = (0, 140, 255)  # Orange
                else:
                    level = "MEDIUM"
                    color = (0, 255, 255)  # Yellow
                
                # Draw detection
                thick = 4 if level == "CRITICAL" else 3 if level == "HIGH" else 2
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, thick)
                
                # Label
                label = f"FIRE {conf:.2f} [{level}]"
                (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
                cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 10, y1), color, -1)
                cv2.putText(frame, label, (x1 + 5, y1 - 6),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Additional info
                info = f"Area:{area} | Fire%:{fire_ratio*100:.0f}"
                cv2.putText(frame, info, (x1, y2 + 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                
                verified_detections += 1
        
        # Update temporal history
        detection_history.append(1 if current_detections else 0)
        recent_count = sum(detection_history)
        is_consistent = recent_count >= MIN_CONSISTENT
        
        # Info panel
        h, w = frame.shape[:2]
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 140), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Title
        cv2.putText(frame, "MULTI-STAGE FIRE DETECTION", (10, 26),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Status
        if is_consistent:
            status = f"🔥 FIRE CONFIRMED ({len(current_detections)} detections)"
            status_color = (0, 0, 255)
        elif current_detections:
            status = f"⚠️  Fire detected ({len(current_detections)}) - verifying..."
            status_color = (0, 255, 255)
        else:
            status = "✓ No Fire Detected"
            status_color = (0, 255, 0)
        
        cv2.putText(frame, status, (10, 58),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        # Stats
        # Update FPS
        elapsed = time.time() - start_time
        if elapsed > 1.0:
            fps = frame_count / elapsed
            frame_count = 0
            start_time = time.time()
        
        accuracy = (verified_detections / total_detections * 100) if total_detections > 0 else 0
        stats = f"FPS:{fps:.1f} | Total:{total_detections} | Verified:{verified_detections} | Rejected:{rejected_detections} | Acc:{accuracy:.0f}%"
        cv2.putText(frame, stats, (10, 88),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Consistency
        consistency = f"Temporal: {recent_count}/{HISTORY_SIZE} frames (need {MIN_CONSISTENT})"
        cons_color = (0, 255, 0) if is_consistent else (180, 180, 180)
        cv2.putText(frame, consistency, (10, 112),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, cons_color, 1)
        
        # Time
        cv2.putText(frame, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                   (10, 134), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)
        
        cv2.imshow("Fire Detection - Multi-Stage Verification", frame)
        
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
    print(f"Total Detections: {total_detections}")
    print(f"Verified (passed all checks): {verified_detections}")
    print(f"Rejected: {rejected_detections}")
    if total_detections > 0:
        print(f"Accuracy: {(verified_detections / total_detections * 100):.1f}%")
    print("\n✅ Detection completed")
