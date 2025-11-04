"""
ESP32-CAM Auto-Discovery via MQTT
Listens to MQTT broadcast and discovers ESP32-CAM IP automatically
"""

import paho.mqtt.client as mqtt
import json
import time
from datetime import datetime

# MQTT Configuration
MQTT_BROKER = "13.213.57.228"
MQTT_PORT = 1883
MQTT_USER = "zaks"
MQTT_PASSWORD = "engganngodinginginmcu"
TOPIC_IP_ANNOUNCE = "lab/zaks/esp32cam/ip"

# Discovered cameras
discovered_cameras = {}
running = True

def on_connect(client, userdata, flags, rc, properties=None):
    """Callback when connected to MQTT broker"""
    if rc == 0:
        print(f"✅ Connected to MQTT broker: {MQTT_BROKER}:{MQTT_PORT}")
        print(f"📡 Listening for ESP32-CAM broadcasts on: {TOPIC_IP_ANNOUNCE}")
        print()
        
        # Subscribe to IP announcement topic
        client.subscribe(TOPIC_IP_ANNOUNCE)
        print("⏳ Waiting for ESP32-CAM IP broadcasts (30 seconds)...")
        print("   (ESP32-CAM broadcasts every 30 seconds)")
        print()
    else:
        print(f"❌ Connection failed with code {rc}")

def on_message(client, userdata, msg):
    """Callback when message received"""
    global discovered_cameras
    
    try:
        payload = json.loads(msg.payload.decode())
        
        camera_id = payload.get('id', 'unknown')
        ip = payload.get('ip', 'unknown')
        stream_url = payload.get('stream_url', '')
        signal = payload.get('rssi', 0)
        uptime = payload.get('uptime', 0)
        
        # Store camera info
        discovered_cameras[camera_id] = {
            'ip': ip,
            'stream_url': stream_url,
            'signal': signal,
            'uptime': uptime,
            'last_seen': time.time()
        }
        
        print(f"🔍 Discovered ESP32-CAM:")
        print(f"   ID: {camera_id}")
        print(f"   IP: {ip}")
        print(f"   Stream: {stream_url}")
        print(f"   Signal: {signal} dBm")
        print(f"   Uptime: {uptime}s")
        print()
        
    except Exception as e:
        print(f"⚠️  Error parsing message: {e}")

def discover_esp32_cameras(timeout=30):
    """
    Discover ESP32-CAM devices via MQTT
    
    Args:
        timeout: How long to listen (seconds)
    
    Returns:
        dict: Discovered cameras
    """
    global running
    
    print("\n" + "="*70)
    print("🔍 ESP32-CAM AUTO-DISCOVERY VIA MQTT")
    print("="*70)
    print()
    
    try:
        # Create MQTT client
        try:
            client = mqtt.Client(
                callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                client_id=f"fire_detector_discovery_{int(time.time())}"
            )
        except (AttributeError, TypeError):
            client = mqtt.Client(
                client_id=f"fire_detector_discovery_{int(time.time())}",
                protocol=mqtt.MQTTv311
            )
        
        # Set callbacks
        client.on_connect = on_connect
        client.on_message = on_message
        
        # Set credentials
        if MQTT_USER:
            client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
        
        # Connect
        print(f"📡 Connecting to MQTT broker: {MQTT_BROKER}:{MQTT_PORT}")
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        
        # Start loop
        client.loop_start()
        
        # Wait for timeout
        start_time = time.time()
        while (time.time() - start_time) < timeout:
            remaining = int(timeout - (time.time() - start_time))
            if remaining % 5 == 0 and remaining > 0:
                print(f"⏳ {remaining}s remaining...")
            time.sleep(1)
        
        # Stop loop
        client.loop_stop()
        client.disconnect()
        
        print()
        print("="*70)
        print(f"🔍 DISCOVERY COMPLETE - Found {len(discovered_cameras)} camera(s)")
        print("="*70)
        print()
        
        return discovered_cameras
        
    except Exception as e:
        print(f"❌ Discovery error: {e}")
        return {}

if __name__ == "__main__":
    cameras = discover_esp32_cameras(timeout=35)
    
    if len(cameras) == 0:
        print("❌ No ESP32-CAM found!")
        print()
        print("Troubleshooting:")
        print("  1. Check ESP32-CAM is powered on")
        print("  2. Verify ESP32-CAM is connected to WiFi")
        print("  3. Check MQTT broker is accessible")
        print("  4. Verify MQTT topic: " + TOPIC_IP_ANNOUNCE)
        print("  5. Wait longer (ESP32 broadcasts every 30 seconds)")
        exit(1)
    
    print("📋 DISCOVERED CAMERAS:")
    print("="*70)
    
    camera_list = []
    for idx, (cam_id, info) in enumerate(cameras.items(), 1):
        print(f"\n{idx}. Camera ID: {cam_id}")
        print(f"   IP Address: {info['ip']}")
        print(f"   Stream URL: {info['stream_url']}")
        print(f"   Signal: {info['signal']} dBm")
        print(f"   Uptime: {info['uptime']}s")
        
        camera_list.append(info)
    
    print()
    print("="*70)
    
    # If only one camera, auto-select
    if len(camera_list) == 1:
        selected = camera_list[0]
        print(f"\n✅ Auto-selected: {selected['ip']}")
        print(f"   Stream: {selected['stream_url']}")
        print()
        print("Copy this IP to use in fire_detect_esp32_ultimate.py:")
        print(f"   {selected['ip']}")
    else:
        print(f"\n💡 Multiple cameras found. Select one:")
        for idx, cam in enumerate(camera_list, 1):
            print(f"   {idx}. {cam['ip']}")
