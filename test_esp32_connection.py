"""
🔧 ESP32-CAM Connection Test
Test ESP32-CAM stream before running main detector
"""

import cv2
import numpy as np
import requests
import json
import time
from datetime import datetime

print("\n" + "="*70)
print("🔧 ESP32-CAM CONNECTION TEST")
print("="*70)

# Load config
if not json.loads(open('config_esp32_ultra.json').read() if os.path.exists('config_esp32_ultra.json') else '{}'):
    ESP32_URL = input("\nEnter ESP32-CAM URL (e.g., http://192.168.1.100:81/stream): ")
else:
    import os
    config = json.load(open('config_esp32_ultra.json'))
    ESP32_URL = config.get('esp32_cam_url', 'http://192.168.1.100:81/stream')

print(f"\n📍 Testing: {ESP32_URL}")
print("="*70)

# Test 1: Basic HTTP connection
print("\n[Test 1/4] Basic HTTP Connection...")
try:
    response = requests.get(ESP32_URL.replace('/stream', ''), timeout=3)
    print(f"✅ HTTP Response: {response.status_code}")
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print("\n💡 Troubleshooting:")
    print("   1. Check ESP32-CAM is powered ON")
    print("   2. Check WiFi connection (same network)")
    print("   3. Ping the IP: ping 192.168.1.100")
    print("   4. Check ESP32-CAM web interface in browser")
    exit(1)

# Test 2: Stream endpoint
print("\n[Test 2/4] Stream Endpoint...")
try:
    stream = requests.get(ESP32_URL, stream=True, timeout=5)
    if stream.status_code == 200:
        print("✅ Stream endpoint OK")
    else:
        print(f"❌ Stream error: {stream.status_code}")
        exit(1)
except Exception as e:
    print(f"❌ Stream failed: {e}")
    exit(1)

# Test 3: Parse MJPEG frames
print("\n[Test 3/4] Parsing MJPEG Frames...")
bytes_data = b''
frame_count = 0
start_time = time.time()

try:
    for chunk in stream.iter_content(chunk_size=1024):
        bytes_data += chunk
        a = bytes_data.find(b'\xff\xd8')
        b = bytes_data.find(b'\xff\xd9')
        
        if a != -1 and b != -1:
            jpg = bytes_data[a:b+2]
            bytes_data = bytes_data[b+2:]
            
            frame = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
            
            if frame is not None:
                frame_count += 1
                
                if frame_count == 1:
                    h, w = frame.shape[:2]
                    print(f"✅ First frame received!")
                    print(f"   Resolution: {w}x{h}")
                    print(f"   Channels: {frame.shape[2]}")
                
                if frame_count >= 10:
                    break
    
    elapsed = time.time() - start_time
    fps = frame_count / elapsed
    
    print(f"✅ Parsed {frame_count} frames in {elapsed:.1f}s")
    print(f"   FPS: {fps:.1f}")
    
except Exception as e:
    print(f"❌ Parse error: {e}")
    exit(1)

# Test 4: Display test
print("\n[Test 4/4] Display Test...")
print("Opening live stream window...")
print("Press 'q' to quit, 's' to save screenshot")

stream = requests.get(ESP32_URL, stream=True, timeout=5)
bytes_data = b''
frame_count = 0
start_time = time.time()

try:
    for chunk in stream.iter_content(chunk_size=1024):
        bytes_data += chunk
        a = bytes_data.find(b'\xff\xd8')
        b = bytes_data.find(b'\xff\xd9')
        
        if a != -1 and b != -1:
            jpg = bytes_data[a:b+2]
            bytes_data = bytes_data[b+2:]
            
            frame = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
            
            if frame is not None:
                frame_count += 1
                
                # Calculate FPS
                elapsed = time.time() - start_time
                if elapsed > 1.0:
                    fps = frame_count / elapsed
                    frame_count = 0
                    start_time = time.time()
                else:
                    fps = 0
                
                # Info overlay
                h, w = frame.shape[:2]
                cv2.rectangle(frame, (0, 0), (w, 60), (0, 0, 0), -1)
                cv2.putText(frame, "ESP32-CAM CONNECTION TEST", (10, 25),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(frame, f"FPS: {fps:.1f} | Resolution: {w}x{h}",
                           (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                cv2.imshow("ESP32-CAM Test", frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    filename = f"esp32_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                    cv2.imwrite(filename, frame)
                    print(f"📸 Screenshot saved: {filename}")

except KeyboardInterrupt:
    print("\n⚠️  Interrupted")

finally:
    cv2.destroyAllWindows()

print("\n" + "="*70)
print("✅ ALL TESTS PASSED!")
print("="*70)
print("\n🎉 ESP32-CAM is ready for fire detection!")
print(f"   URL: {ESP32_URL}")
print("\nNext steps:")
print("   1. Update config_esp32_ultra.json with correct IP")
print("   2. Run: python fire_esp32_mqtt_ultra.py")
print("   Or:  run_esp32_ultra.bat")
