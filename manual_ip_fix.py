"""
Quick Fix: Manual IP Cache Creator
Untuk bypass MQTT auto-discovery yang timeout
"""
import json
from datetime import datetime

# IP dari Serial Monitor ESP32-CAM
ESP32_IP = "10.148.218.219"

# Create cache file
cache_data = {
    'ip': ESP32_IP,
    'stream_url': f"http://{ESP32_IP}:81/stream",
    'hostname': f"esp32cam-manual",
    'last_seen': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

# Save to cache
with open('esp32_ip_cache.json', 'w') as f:
    json.dump(cache_data, f, indent=4)

print("✅ Cache file created:")
print(f"   IP: {ESP32_IP}")
print(f"   Stream: http://{ESP32_IP}:81/stream")
print(f"   File: esp32_ip_cache.json")

# Update config files
configs = [
    "config_yolov10.json",
    "config_esp32_ultra.json",
    "config_esp32_gemini.json"
]

for config_file in configs:
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        config['esp32_cam_url'] = f"http://{ESP32_IP}:81/stream"
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=4)
        
        print(f"✅ Updated: {config_file}")
    except Exception as e:
        print(f"⚠️  Error updating {config_file}: {e}")

print("\n🎉 Done! You can now run:")
print("   python firedetect_mqtt.py")
