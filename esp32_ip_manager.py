"""
ESP32-CAM IP Manager - Auto Discovery via MQTT
===============================================
Solusi untuk ESP32-CAM dengan IP yang selalu berubah:
1. Subscribe ke MQTT untuk mendapatkan IP terbaru
2. Auto-update config files
3. Cache IP untuk startup cepat

Author: AI Assistant
Date: November 2025
"""

import paho.mqtt.client as mqtt
import json
import time
import os
from datetime import datetime
from pathlib import Path


class ESP32IPManager:
    def __init__(self):
        """Initialize IP Manager"""
        print("\n" + "="*70)
        print("📡 ESP32-CAM IP MANAGER")
        print("="*70)
        
        # MQTT Config
        self.mqtt_host = "13.213.57.228"
        self.mqtt_port = 1883
        self.mqtt_user = "zaks"
        self.mqtt_password = "engganngodinginginmcu"
        self.topic_ip = "lab/zaks/esp32cam/ip"
        
        # IP Storage
        self.cache_file = "esp32_ip_cache.json"
        self.esp32_ip = None
        self.stream_url = None
        self.hostname = None
        self.last_seen = None
        
        # Config files to update
        self.config_files = [
            "config_yolov10.json",
            "config_esp32_ultra.json",
            "config_esp32_gemini.json"
        ]
        
        # Load cached IP
        self.load_cache()
        
        # MQTT Client
        self.client = mqtt.Client(client_id="ip-manager", protocol=mqtt.MQTTv311)
        self.client.username_pw_set(self.mqtt_user, self.mqtt_password)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.ip_received = False
    
    def load_cache(self):
        """Load cached IP from file"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    data = json.load(f)
                    self.esp32_ip = data.get('ip')
                    self.stream_url = data.get('stream_url')
                    self.hostname = data.get('hostname')
                    self.last_seen = data.get('last_seen')
                    
                    if self.esp32_ip:
                        print(f"📦 Cached IP found: {self.esp32_ip}")
                        print(f"   Last seen: {self.last_seen}")
                        return True
            except Exception as e:
                print(f"⚠️  Cache read error: {e}")
        
        print("ℹ️  No cached IP found")
        return False
    
    def save_cache(self):
        """Save IP to cache file"""
        try:
            data = {
                'ip': self.esp32_ip,
                'stream_url': self.stream_url,
                'hostname': self.hostname,
                'last_seen': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            with open(self.cache_file, 'w') as f:
                json.dump(data, f, indent=4)
            
            print(f"💾 IP cached: {self.esp32_ip}")
            
        except Exception as e:
            print(f"⚠️  Cache save error: {e}")
    
    def on_connect(self, client, userdata, flags, rc):
        """MQTT connect callback"""
        if rc == 0:
            print(f"✅ MQTT connected: {self.mqtt_host}:{self.mqtt_port}")
            client.subscribe(self.topic_ip)
            print(f"📡 Subscribed to: {self.topic_ip}")
            print("⏳ Waiting for ESP32-CAM IP announcement...")
        else:
            print(f"❌ MQTT connection failed: {rc}")
    
    def on_message(self, client, userdata, msg):
        """MQTT message callback"""
        try:
            payload = json.loads(msg.payload.decode())
            
            self.esp32_ip = payload.get('ip')
            self.stream_url = payload.get('stream_url')
            self.hostname = payload.get('hostname')
            
            print("\n" + "="*70)
            print("📡 ESP32-CAM IP RECEIVED!")
            print("="*70)
            print(f"📍 IP Address: {self.esp32_ip}")
            print(f"📹 Stream URL: {self.stream_url}")
            print(f"🌐 Hostname: {self.hostname}")
            print(f"📶 Signal: {payload.get('rssi', 'N/A')} dBm")
            print("="*70)
            
            # Save to cache
            self.save_cache()
            
            # Update config files
            self.update_configs()
            
            self.ip_received = True
            
        except Exception as e:
            print(f"⚠️  Message parse error: {e}")
    
    def update_configs(self):
        """Update all config files with new IP"""
        if not self.stream_url:
            print("⚠️  No stream URL to update")
            return
        
        print("\n📝 Updating config files...")
        
        for config_file in self.config_files:
            if not os.path.exists(config_file):
                print(f"   ⏭️  Skipped: {config_file} (not found)")
                continue
            
            try:
                # Read config
                with open(config_file, 'r') as f:
                    config = json.load(f)
                
                # Update esp32_cam_url
                old_url = config.get('esp32_cam_url', 'N/A')
                config['esp32_cam_url'] = self.stream_url
                
                # Write back
                with open(config_file, 'w') as f:
                    json.dump(config, f, indent=4)
                
                print(f"   ✅ Updated: {config_file}")
                print(f"      Old: {old_url}")
                print(f"      New: {self.stream_url}")
                
            except Exception as e:
                print(f"   ❌ Error updating {config_file}: {e}")
        
        print("\n✅ Config files updated!")
    
    def wait_for_ip(self, timeout=30):
        """Wait for IP from MQTT"""
        print(f"\n⏳ Waiting up to {timeout} seconds for ESP32-CAM...")
        
        try:
            self.client.connect(self.mqtt_host, self.mqtt_port, 60)
            self.client.loop_start()
            
            start_time = time.time()
            while not self.ip_received and (time.time() - start_time) < timeout:
                time.sleep(0.5)
            
            self.client.loop_stop()
            self.client.disconnect()
            
            if self.ip_received:
                print("\n🎉 IP successfully received and configs updated!")
                return True
            else:
                print("\n⚠️  Timeout waiting for IP")
                if self.esp32_ip:
                    print(f"ℹ️  Using cached IP: {self.esp32_ip}")
                    return True
                return False
                
        except Exception as e:
            print(f"\n❌ MQTT error: {e}")
            return False
    
    def get_stream_url(self):
        """Get current stream URL"""
        return self.stream_url if self.stream_url else None
    
    def test_connection(self):
        """Test if ESP32-CAM is reachable"""
        if not self.esp32_ip:
            print("⚠️  No IP address available")
            return False
        
        print(f"\n🔌 Testing connection to {self.esp32_ip}...")
        
        try:
            import requests
            response = requests.get(
                f"http://{self.esp32_ip}/status",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                print("✅ ESP32-CAM is reachable!")
                print(f"   Status: {data.get('status')}")
                print(f"   Uptime: {data.get('uptime')}s")
                print(f"   Camera: {data.get('camera')}")
                return True
            else:
                print(f"⚠️  HTTP {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False


def main():
    """Main function"""
    manager = ESP32IPManager()
    
    print("\n" + "="*70)
    print("MODES:")
    print("  1. Wait for new IP from ESP32-CAM (MQTT) [DEFAULT]")
    print("  2. Use cached IP")
    print("  3. Test connection")
    print("="*70)
    
    # Auto-run mode 1 if no interaction
    choice = input("\nSelect mode (1/2/3) or press ENTER for auto-discover: ").strip()
    
    if choice == '' or choice == '1':
        print("\n🔄 Starting auto-discovery...")
        if manager.wait_for_ip(timeout=40):
            print("\n✅ IP received and configs updated!")
            manager.test_connection()
        else:
            print("\n⚠️  Auto-discovery failed")
            if manager.esp32_ip:
                print(f"ℹ️  Cached IP available: {manager.esp32_ip}")
    
    elif choice == '2':
        if manager.esp32_ip:
            print(f"\n📍 Cached IP: {manager.esp32_ip}")
            print(f"📹 Stream URL: {manager.stream_url}")
            manager.update_configs()
        else:
            print("\n⚠️  No cached IP available. Use mode 1 first.")
    
    elif choice == '3':
        manager.test_connection()
    
    else:
        print("⚠️  Invalid choice")


def auto_discover_and_update():
    """Auto-discover IP and update configs (for use in other scripts)"""
    manager = ESP32IPManager()
    
    # Try to get IP from MQTT with longer timeout
    print("\n🔍 Auto-discovering ESP32-CAM IP via MQTT...")
    print("⏳ This may take up to 40 seconds...")
    print("💡 Make sure ESP32-CAM is powered on and connected to WiFi\n")
    
    if manager.wait_for_ip(timeout=40):
        return manager.get_stream_url()
    
    # Fallback to cached IP
    if manager.esp32_ip:
        print(f"ℹ️  Using cached IP: {manager.esp32_ip}")
        return manager.stream_url
    
    print("\n❌ No IP discovered and no cache available")
    print("💡 Troubleshooting:")
    print("   1. Check ESP32-CAM power and WiFi connection")
    print("   2. Verify Serial Monitor shows 'MQTT Connected'")
    print("   3. Run 'python esp32_ip_manager.py' manually to test")
    return None


if __name__ == "__main__":
    main()
