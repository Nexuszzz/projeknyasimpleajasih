"""
Simple Fire Detection Test - Debug Version
Untuk test kenapa api tidak terdeteksi
"""

import cv2
from ultralytics import YOLO
import torch

# Check GPU
print("\n" + "="*60)
print("GPU CHECK")
print("="*60)
if torch.cuda.is_available():
    print(f"✅ GPU: {torch.cuda.get_device_name(0)}")
else:
    print("⚠️  CPU mode")
print()

# Load model
MODEL_PATH = "fire_training/fire_yolov8n_best.pt"  # Model yang sudah ada
print("="*60)
print("LOADING MODEL")
print("="*60)
print(f"Model: {MODEL_PATH}")

try:
    model = YOLO(MODEL_PATH)
    print("✅ Model loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    print("\nTrying alternative models...")
    
    # Try other models
    alternatives = [
        "fire_yolov8s_ultra_best.pt",
        "models/fire.pt",
        "yolov8n.pt"
    ]
    
    for alt_model in alternatives:
        try:
            print(f"Trying: {alt_model}")
            model = YOLO(alt_model)
            MODEL_PATH = alt_model
            print(f"✅ Loaded: {alt_model}")
            break
        except:
            continue
    else:
        print("❌ No model found!")
        exit(1)

print()

# VERY LOW threshold for testing
CONF_THRESHOLD = 0.10  # Very low to catch everything!

print("="*60)
print("DETECTION SETTINGS")
print("="*60)
print(f"Confidence threshold: {CONF_THRESHOLD} (VERY LOW for testing)")
print(f"This will detect EVERYTHING - we'll see what YOLO sees")
print()

# Open webcam
print("="*60)
print("STARTING WEBCAM")
print("="*60)
print("Opening webcam...")

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Cannot open webcam!")
    exit(1)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
print("✅ Webcam opened!")
print()
print("="*60)
print("DETECTION ACTIVE")
print("="*60)
print("Instructions:")
print("1. Point camera at fire (candle, lighter, etc)")
print("2. Watch for detection boxes")
print("3. Press 'q' to quit")
print("="*60)
print()

frame_count = 0

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Run detection with VERY LOW threshold
        results = model(frame, conf=CONF_THRESHOLD, verbose=False)
        
        detection_count = 0
        
        for r in results:
            for box in r.boxes:
                detection_count += 1
                
                # Get details
                conf = float(box.conf[0])
                cls = int(box.cls[0])
                bbox = box.xyxy[0].tolist()
                x1, y1, x2, y2 = [int(v) for v in bbox]
                
                # Class name
                class_name = model.names[cls] if cls < len(model.names) else f"Class{cls}"
                
                # Print detection info
                if frame_count % 30 == 0:  # Print every 30 frames
                    print(f"Detection #{detection_count}: {class_name} ({conf:.2f}) at [{x1},{y1}]-[{x2},{y2}]")
                
                # Draw bounding box
                color = (0, 255, 0) if conf > 0.5 else (0, 255, 255)  # Green if high conf, yellow if low
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                
                # Label
                label = f"{class_name} {conf:.2f}"
                cv2.putText(frame, label, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Info overlay
        info = f"Detections: {detection_count} | Threshold: {CONF_THRESHOLD} | Frame: {frame_count}"
        cv2.putText(frame, info, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        status = "DETECTING..." if detection_count > 0 else "No detections (try showing fire)"
        status_color = (0, 255, 0) if detection_count > 0 else (0, 0, 255)
        cv2.putText(frame, status, (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
        
        # Show
        cv2.imshow("Fire Detection Test - DEBUG MODE", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\n⚠️  Interrupted")

finally:
    cap.release()
    cv2.destroyAllWindows()
    print("\n✅ Test completed")
    print(f"Total frames processed: {frame_count}")
