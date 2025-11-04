"""
Fire Detection ESP32 Ultimate + WhatsApp Photo Integration
-----------------------------------------------------------
Enhanced version with automatic WhatsApp photo notification

Features:
- YOLOv8 real-time fire detection from ESP32-CAM
- Gemini AI verification (optional)
- Auto-send photo to WhatsApp when fire detected
- MQTT publishing for web dashboard
- Cooldown mechanism to prevent spam

Usage:
    python fire_detect_esp32_whatsapp.py
"""

import cv2
import torch
import numpy as np
from ultralytics import YOLO
import requests
import paho.mqtt.client as mqtt
import json
import time
from datetime import datetime
import os

# Import WhatsApp helper
try:
    from fire_whatsapp_helper import send_fire_photo_to_whatsapp
    WHATSAPP_ENABLED = True
    print("✅ WhatsApp helper loaded")
except ImportError:
    WHATSAPP_ENABLED = False
    print("⚠️  WhatsApp helper not found. Photo sending disabled.")

# ============================================================================
# CONFIGURATION
# ============================================================================

# ESP32-CAM Configuration
ESP32_CAM_IP = "10.148.218.219"
ESP32_STREAM_URL = f"http://{ESP32_CAM_IP}:81/stream"
CAMERA_ID = "esp32cam_lab"

# YOLO Model
YOLO_MODEL = "yolov8n.pt"  # or "fire.pt" if you have custom trained model
CONFIDENCE_THRESHOLD = 0.5
IOU_THRESHOLD = 0.45

# Proxy Server
PROXY_URL = "http://localhost:8080"

# MQTT Configuration
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_USERNAME = "zakaria"
MQTT_PASSWORD = "zaks123"
MQTT_TOPIC_ALERT = "lab/zaks/alert"
MQTT_TOPIC_EVENT = "lab/zaks/event"

# Gemini AI (Optional)
GEMINI_ENABLED = False  # Set True if you have API key
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# WhatsApp Configuration
WHATSAPP_ENABLED = WHATSAPP_ENABLED  # Auto-detected from import
WHATSAPP_COOLDOWN = 60  # seconds between notifications

# Display
SHOW_DISPLAY = True
DISPLAY_WIDTH = 1280
DISPLAY_HEIGHT = 720

# ============================================================================
# GLOBAL STATE
# ============================================================================

fire_detected_count = 0
last_whatsapp_sent = 0
mqtt_client = None


# ============================================================================
# MQTT SETUP
# ============================================================================

def mqtt_on_connect(client, userdata, flags, rc):
    """MQTT connection callback"""
    if rc == 0:
        print("✅ MQTT Connected")
    else:
        print(f"❌ MQTT Connection failed: {rc}")

def mqtt_on_disconnect(client, userdata, rc):
    """MQTT disconnection callback"""
    print(f"🔌 MQTT Disconnected: {rc}")

def setup_mqtt():
    """Initialize MQTT client"""
    global mqtt_client
    
    mqtt_client = mqtt.Client(f"fire_detect_{int(time.time())}")
    mqtt_client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    mqtt_client.on_connect = mqtt_on_connect
    mqtt_client.on_disconnect = mqtt_on_disconnect
    
    try:
        mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
        mqtt_client.loop_start()
        return True
    except Exception as e:
        print(f"❌ MQTT connection error: {e}")
        return False


# ============================================================================
# GEMINI AI VERIFICATION (Optional)
# ============================================================================

def verify_with_gemini(frame, bbox):
    """
    Verify fire detection with Gemini AI
    
    Args:
        frame: OpenCV frame
        bbox: [x1, y1, x2, y2]
        
    Returns:
        Tuple[bool, float, str]: (verified, score, reason)
    """
    if not GEMINI_ENABLED or not GEMINI_API_KEY:
        return False, 0.0, "Gemini disabled"
    
    try:
        import google.generativeai as genai
        from PIL import Image
        import io
        
        # Configure Gemini
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Crop to ROI
        x1, y1, x2, y2 = map(int, bbox)
        roi = frame[y1:y2, x1:x2]
        
        # Convert to PIL
        roi_rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(roi_rgb)
        
        # Prepare prompt
        prompt = """
        Analyze this image and determine if it shows a real fire or flame.
        
        Consider:
        - Flame shape and patterns
        - Color characteristics (red, orange, yellow)
        - Light intensity and heat signatures
        - Context and surrounding environment
        
        Respond in JSON format:
        {
            "is_fire": true/false,
            "confidence": 0.0-1.0,
            "reason": "brief explanation"
        }
        """
        
        # Generate response
        response = model.generate_content([prompt, pil_img])
        
        # Parse response
        text = response.text.strip()
        if '```json' in text:
            text = text.split('```json')[1].split('```')[0].strip()
        
        result = json.loads(text)
        
        return (
            result.get('is_fire', False),
            result.get('confidence', 0.0),
            result.get('reason', 'No reason provided')
        )
        
    except Exception as e:
        print(f"⚠️  Gemini verification error: {e}")
        return False, 0.0, str(e)


# ============================================================================
# FIRE DETECTION PROCESSING
# ============================================================================

def process_frame(frame, model):
    """
    Process frame untuk fire detection
    
    Args:
        frame: OpenCV frame
        model: YOLO model
        
    Returns:
        Tuple: (frame_with_boxes, detections_list)
    """
    global fire_detected_count, last_whatsapp_sent
    
    # Run detection
    results = model(frame, conf=CONFIDENCE_THRESHOLD, iou=IOU_THRESHOLD)
    
    detections = []
    fire_detected_this_frame = False
    
    for result in results:
        boxes = result.boxes
        
        for box in boxes:
            # Get box info
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            conf = float(box.conf[0])
            cls = int(box.cls[0])
            
            # Check if fire class (adjust based on your model)
            # For custom fire model, cls might be 0
            # For COCO model, check specific classes
            if conf >= CONFIDENCE_THRESHOLD:
                fire_detected_this_frame = True
                
                # Draw bbox
                color = (0, 0, 255)  # Red
                thickness = 3
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, thickness)
                
                # Draw label
                label = f"Fire {conf*100:.1f}%"
                cv2.putText(
                    frame,
                    label,
                    (int(x1), int(y1) - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    color,
                    2
                )
                
                # Store detection info
                detection = {
                    'bbox': [float(x1), float(y1), float(x2), float(y2)],
                    'confidence': conf,
                    'class': cls
                }
                detections.append(detection)
    
    # Handle fire detected
    if fire_detected_this_frame:
        fire_detected_count += 1
        
        # Process first detection for notifications
        if detections:
            main_detection = detections[0]  # Highest confidence
            bbox = main_detection['bbox']
            conf = main_detection['confidence']
            
            # Gemini verification (optional)
            gemini_verified = False
            gemini_score = 0.0
            gemini_reason = ""
            
            if GEMINI_ENABLED:
                print("🤖 Verifying with Gemini AI...")
                gemini_verified, gemini_score, gemini_reason = verify_with_gemini(frame, bbox)
                print(f"   Result: {gemini_verified} ({gemini_score:.2f})")
            
            # Send to WhatsApp (with cooldown check)
            current_time = time.time()
            if WHATSAPP_ENABLED and (current_time - last_whatsapp_sent) >= WHATSAPP_COOLDOWN:
                print("\n📱 Sending fire photo to WhatsApp...")
                
                success, message = send_fire_photo_to_whatsapp(
                    frame=frame,
                    confidence=conf,
                    bbox=bbox,
                    camera_ip=ESP32_CAM_IP,
                    camera_id=CAMERA_ID,
                    gemini_score=gemini_score if GEMINI_ENABLED else None,
                    gemini_verified=gemini_verified,
                    gemini_reason=gemini_reason if GEMINI_ENABLED else None,
                    draw_bbox=True,
                    proxy_url=PROXY_URL
                )
                
                if success:
                    print(f"   ✅ {message}")
                    last_whatsapp_sent = current_time
                else:
                    print(f"   ❌ {message}")
            
            # Publish to MQTT
            if mqtt_client and mqtt_client.is_connected():
                alert_data = {
                    'type': 'fire_alert',
                    'confidence': conf,
                    'bbox': bbox,
                    'camera_ip': ESP32_CAM_IP,
                    'camera_id': CAMERA_ID,
                    'gemini_verified': gemini_verified,
                    'gemini_score': gemini_score,
                    'timestamp': datetime.now().isoformat()
                }
                
                mqtt_client.publish(
                    MQTT_TOPIC_ALERT,
                    json.dumps(alert_data),
                    qos=1
                )
    else:
        fire_detected_count = 0
    
    # Add status text
    status_text = f"Fire Detections: {len(detections)}"
    cv2.putText(
        frame,
        status_text,
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0) if not fire_detected_this_frame else (0, 0, 255),
        2
    )
    
    # Add timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(
        frame,
        timestamp,
        (10, frame.shape[0] - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )
    
    return frame, detections


# ============================================================================
# MAIN LOOP
# ============================================================================

def main():
    """Main detection loop"""
    print("=" * 70)
    print("🔥 FIRE DETECTION SYSTEM - ESP32-CAM + WhatsApp Integration")
    print("=" * 70)
    print(f"\n📷 Camera: {ESP32_STREAM_URL}")
    print(f"🤖 YOLO Model: {YOLO_MODEL}")
    print(f"📡 Proxy: {PROXY_URL}")
    print(f"📱 WhatsApp: {'✅ Enabled' if WHATSAPP_ENABLED else '❌ Disabled'}")
    print(f"🔮 Gemini AI: {'✅ Enabled' if GEMINI_ENABLED else '❌ Disabled'}")
    print(f"\n⏳ Initializing...\n")
    
    # Setup MQTT
    if setup_mqtt():
        print("✅ MQTT Ready")
    else:
        print("⚠️  MQTT Disabled (continuing without MQTT)")
    
    # Load YOLO model
    print(f"📦 Loading YOLO model: {YOLO_MODEL}...")
    model = YOLO(YOLO_MODEL)
    print("✅ Model loaded")
    
    # Connect to ESP32-CAM stream
    print(f"\n📹 Connecting to ESP32-CAM: {ESP32_STREAM_URL}...")
    cap = cv2.VideoCapture(ESP32_STREAM_URL)
    
    if not cap.isOpened():
        print(f"❌ Failed to connect to {ESP32_STREAM_URL}")
        print("\n🔧 Troubleshooting:")
        print("   1. Check ESP32-CAM is powered on")
        print("   2. Verify IP address is correct")
        print("   3. Try opening stream in browser")
        return
    
    print("✅ Stream connected")
    print("\n" + "=" * 70)
    print("🚀 DETECTION STARTED")
    print("=" * 70)
    print("Press 'q' to quit\n")
    
    fps_start_time = time.time()
    fps_frame_count = 0
    fps = 0
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("⚠️  Failed to read frame. Reconnecting...")
                time.sleep(1)
                cap.release()
                cap = cv2.VideoCapture(ESP32_STREAM_URL)
                continue
            
            # Calculate FPS
            fps_frame_count += 1
            if fps_frame_count >= 30:
                fps_end_time = time.time()
                fps = fps_frame_count / (fps_end_time - fps_start_time)
                fps_start_time = fps_end_time
                fps_frame_count = 0
            
            # Process frame
            processed_frame, detections = process_frame(frame, model)
            
            # Add FPS
            cv2.putText(
                processed_frame,
                f"FPS: {fps:.1f}",
                (processed_frame.shape[1] - 150, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )
            
            # Show frame
            if SHOW_DISPLAY:
                display_frame = cv2.resize(processed_frame, (DISPLAY_WIDTH, DISPLAY_HEIGHT))
                cv2.imshow('Fire Detection - ESP32-CAM + WhatsApp', display_frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("\n🛑 Quit requested")
                    break
    
    except KeyboardInterrupt:
        print("\n\n🛑 Interrupted by user (Ctrl+C)")
    
    finally:
        print("\n🧹 Cleaning up...")
        cap.release()
        cv2.destroyAllWindows()
        
        if mqtt_client:
            mqtt_client.loop_stop()
            mqtt_client.disconnect()
        
        print("✅ Cleanup complete")
        print("\n" + "=" * 70)
        print("👋 Fire Detection System stopped")
        print("=" * 70)


if __name__ == "__main__":
    main()
