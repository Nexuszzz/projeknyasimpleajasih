"""
📊 MQTT MONITORING DASHBOARD
Real-time monitoring of fire detection system
"""

import paho.mqtt.client as mqtt
import json
import time
from datetime import datetime
from collections import deque
import os

# Config
MQTT_HOST = "13.213.57.228"
MQTT_PORT = 1883
MQTT_USER = "zaks"
MQTT_PASSWORD = "engganngodinginginmcu"
TOPIC_ALERT = "lab/zaks/alert"
TOPIC_EVENT = "lab/zaks/event"

# Stats
alerts = deque(maxlen=100)
events = deque(maxlen=50)
last_heartbeat = None
detector_status = "Unknown"
total_alerts = 0
total_events = 0

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def on_connect(client, userdata, flags, rc):
    global detector_status
    if rc == 0:
        detector_status = "Connected"
        client.subscribe(TOPIC_ALERT, qos=1)
        client.subscribe(TOPIC_EVENT, qos=0)
        print("✅ Connected to MQTT broker")
    else:
        detector_status = "Connection Failed"
        print(f"❌ Connection failed: {rc}")

def on_message(client, userdata, msg):
    global last_heartbeat, total_alerts, total_events, detector_status
    
    try:
        payload = json.loads(msg.payload.decode())
        
        if msg.topic == TOPIC_ALERT:
            total_alerts += 1
            alert_data = {
                "time": datetime.now().strftime("%H:%M:%S"),
                "confidence": payload.get("confidence", 0),
                "level": payload.get("level", "UNKNOWN"),
                "src": payload.get("src", "unknown")
            }
            alerts.append(alert_data)
        
        elif msg.topic == TOPIC_EVENT:
            total_events += 1
            event_type = payload.get("event", "unknown")
            
            if event_type == "heartbeat":
                last_heartbeat = datetime.now()
                detector_status = "Online"
            elif event_type == "ultra_online":
                detector_status = "Online"
            elif event_type == "ultra_offline":
                detector_status = "Offline"
            
            event_data = {
                "time": datetime.now().strftime("%H:%M:%S"),
                "event": event_type,
                "data": payload
            }
            events.append(event_data)
    
    except Exception as e:
        print(f"⚠️  Parse error: {e}")

def draw_dashboard():
    clear_screen()
    
    print("╔" + "="*78 + "╗")
    print("║" + " "*20 + "🔥 FIRE DETECTION MONITORING DASHBOARD" + " "*19 + "║")
    print("╚" + "="*78 + "╝")
    print()
    
    # System Status
    print("┌─ SYSTEM STATUS " + "─"*61 + "┐")
    print(f"│ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}" + " "*47 + "│")
    print(f"│ Detector: {detector_status}" + " "*(67-len(detector_status)) + "│")
    
    if last_heartbeat:
        age = (datetime.now() - last_heartbeat).seconds
        hb_text = f"Last heartbeat: {age}s ago"
        print(f"│ {hb_text}" + " "*(76-len(hb_text)) + "│")
    
    print("└" + "─"*78 + "┘")
    print()
    
    # Statistics
    print("┌─ STATISTICS " + "─"*64 + "┐")
    print(f"│ Total Alerts: {total_alerts}" + " "*(65-len(str(total_alerts))) + "│")
    print(f"│ Total Events: {total_events}" + " "*(65-len(str(total_events))) + "│")
    print("└" + "─"*78 + "┘")
    print()
    
    # Recent Alerts
    print("┌─ RECENT ALERTS (Last 10) " + "─"*50 + "┐")
    if alerts:
        recent_alerts = list(alerts)[-10:]
        for a in reversed(recent_alerts):
            level_color = a['level']
            line = f"│ [{a['time']}] {level_color:8s} | Conf: {a['confidence']:.2f} | From: {a['src']}"
            print(line + " "*(78-len(line)) + "│")
    else:
        print("│ No alerts yet" + " "*63 + "│")
    print("└" + "─"*78 + "┘")
    print()
    
    # Recent Events
    print("┌─ RECENT EVENTS (Last 5) " + "─"*51 + "┐")
    if events:
        recent_events = list(events)[-5:]
        for e in reversed(recent_events):
            line = f"│ [{e['time']}] {e['event']}"
            print(line + " "*(78-len(line)) + "│")
    else:
        print("│ No events yet" + " "*63 + "│")
    print("└" + "─"*78 + "┘")
    print()
    
    print("Press Ctrl+C to exit")

# Main
print("🔧 Connecting to MQTT broker...")
print(f"   Host: {MQTT_HOST}:{MQTT_PORT}")

client = mqtt.Client(client_id="monitor-dashboard", protocol=mqtt.MQTTv311)
client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
client.on_connect = on_connect
client.on_message = on_message

try:
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    client.loop_start()
    
    print("✅ Dashboard starting...")
    time.sleep(1)
    
    # Main loop
    while True:
        draw_dashboard()
        time.sleep(1)

except KeyboardInterrupt:
    print("\n\n⚠️  Shutting down...")
    client.loop_stop()
    client.disconnect()
    print("✅ Goodbye!")

except Exception as e:
    print(f"\n❌ Error: {e}")
    client.loop_stop()
    client.disconnect()
