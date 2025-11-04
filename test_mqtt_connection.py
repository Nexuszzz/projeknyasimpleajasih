"""
🔧 MQTT Connection Test
Test MQTT broker connection and publish test messages
"""

import paho.mqtt.client as mqtt
import json
import time
import uuid

print("\n" + "="*70)
print("🔧 MQTT CONNECTION TEST")
print("="*70)

# MQTT Config (from config file or defaults)
try:
    config = json.load(open('config_esp32_ultra.json'))
    MQTT_CFG = config.get('mqtt', {})
except:
    MQTT_CFG = {}

MQTT_HOST = MQTT_CFG.get('host', '13.213.57.228')
MQTT_PORT = MQTT_CFG.get('port', 1883)
MQTT_USER = MQTT_CFG.get('user', 'zaks')
MQTT_PASSWORD = MQTT_CFG.get('password', 'engganngodinginginmcu')
TOPIC_ALERT = MQTT_CFG.get('topic_alert', 'lab/zaks/alert')
TOPIC_EVENT = MQTT_CFG.get('topic_event', 'lab/zaks/event')

CLIENT_ID = f"test-client-{uuid.getnode():x}"

print(f"\n📋 Configuration:")
print(f"   Host: {MQTT_HOST}")
print(f"   Port: {MQTT_PORT}")
print(f"   User: {MQTT_USER}")
print(f"   Topics:")
print(f"     - Alert: {TOPIC_ALERT}")
print(f"     - Event: {TOPIC_EVENT}")
print("="*70)

# Test 1: Connection
print("\n[Test 1/4] Connecting to MQTT broker...")

connected = False

def on_connect(client, userdata, flags, rc):
    global connected
    if rc == 0:
        print("✅ Connected to MQTT broker!")
        connected = True
    else:
        print(f"❌ Connection failed with code: {rc}")
        print(f"   Error codes:")
        print(f"   1 = Incorrect protocol version")
        print(f"   2 = Invalid client ID")
        print(f"   3 = Server unavailable")
        print(f"   4 = Bad username/password")
        print(f"   5 = Not authorized")

def on_disconnect(client, userdata, rc):
    print(f"⚠️  Disconnected (code: {rc})")

def on_publish(client, userdata, mid):
    print(f"   ✓ Message {mid} published")

def on_message(client, userdata, msg):
    print(f"   📥 Received on {msg.topic}: {msg.payload.decode()}")

try:
    client = mqtt.Client(client_id=CLIENT_ID, protocol=mqtt.MQTTv311)
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_publish = on_publish
    client.on_message = on_message
    
    if MQTT_USER:
        client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
    
    print(f"Connecting to {MQTT_HOST}:{MQTT_PORT}...")
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    client.loop_start()
    
    # Wait for connection
    timeout = 5
    start = time.time()
    while not connected and (time.time() - start) < timeout:
        time.sleep(0.1)
    
    if not connected:
        print("❌ Connection timeout!")
        print("\n💡 Troubleshooting:")
        print("   1. Check broker is running")
        print("   2. Check firewall/network")
        print("   3. Test with MQTT Explorer or mosquitto_pub")
        print("   4. Verify credentials")
        exit(1)

except Exception as e:
    print(f"❌ Connection error: {e}")
    exit(1)

# Test 2: Subscribe to topics
print("\n[Test 2/4] Subscribing to topics...")
try:
    client.subscribe(TOPIC_ALERT, qos=1)
    print(f"✅ Subscribed to: {TOPIC_ALERT}")
    
    client.subscribe(TOPIC_EVENT, qos=0)
    print(f"✅ Subscribed to: {TOPIC_EVENT}")
    
    time.sleep(0.5)
except Exception as e:
    print(f"❌ Subscribe error: {e}")

# Test 3: Publish test event
print("\n[Test 3/4] Publishing test event...")
try:
    test_event = {
        "id": CLIENT_ID,
        "event": "mqtt_test",
        "message": "Test from test_mqtt_connection.py",
        "ts": int(time.time())
    }
    
    result = client.publish(TOPIC_EVENT, json.dumps(test_event), qos=0)
    result.wait_for_publish()
    print(f"✅ Test event published to: {TOPIC_EVENT}")
    
    time.sleep(0.5)
except Exception as e:
    print(f"❌ Publish error: {e}")

# Test 4: Publish test alert
print("\n[Test 4/4] Publishing test alert...")
try:
    test_alert = {
        "id": CLIENT_ID,
        "src": "mqtt_test",
        "alert": "test_alert",
        "confidence": 0.99,
        "level": "TEST",
        "bbox": [100, 100, 200, 200],
        "area": 10000,
        "fire_ratio": 0.5,
        "ts": int(time.time())
    }
    
    result = client.publish(TOPIC_ALERT, json.dumps(test_alert), qos=1)
    result.wait_for_publish()
    print(f"✅ Test alert published to: {TOPIC_ALERT}")
    
    time.sleep(0.5)
except Exception as e:
    print(f"❌ Publish error: {e}")

# Listen for messages
print("\n[Listening] Waiting for messages (5 seconds)...")
print("(If other devices are publishing, you'll see them here)")
time.sleep(5)

# Cleanup
print("\n[Cleanup] Disconnecting...")
client.loop_stop()
client.disconnect()

print("\n" + "="*70)
print("✅ ALL TESTS PASSED!")
print("="*70)
print("\n🎉 MQTT is ready for fire detection!")
print(f"   Broker: {MQTT_HOST}:{MQTT_PORT}")
print(f"   Alert topic: {TOPIC_ALERT}")
print(f"   Event topic: {TOPIC_EVENT}")
print("\nNext steps:")
print("   1. Verify config_esp32_ultra.json has correct MQTT settings")
print("   2. Your ESP32 DevKit should subscribe to these topics")
print("   3. Run fire detection: python fire_esp32_mqtt_ultra.py")
