"""
Quick ESP32-CAM Stream Test
"""
import urllib.request
import socket
import sys

ip = "10.185.89.219"
stream_url = f"http://{ip}:81/stream"

print("\n" + "="*70)
print("🔍 ESP32-CAM QUICK TEST")
print("="*70)
print(f"IP: {ip}")
print(f"Stream URL: {stream_url}")
print()

# Test port 81
print("[1/2] Testing port 81 connectivity...")
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    result = sock.connect_ex((ip, 81))
    sock.close()
    
    if result == 0:
        print("     ✅ Port 81 is OPEN and accessible")
    else:
        print(f"     ❌ Port 81 connection failed (error code: {result})")
        print("\nPossible issues:")
        print("  - ESP32-CAM stream server not running")
        print("  - Firewall blocking port 81")
        print("  - ESP32-CAM crashed or rebooting")
        sys.exit(1)
except Exception as e:
    print(f"     ❌ Socket error: {e}")
    sys.exit(1)

# Test HTTP stream
print()
print("[2/2] Testing HTTP stream endpoint...")
try:
    req = urllib.request.Request(stream_url)
    req.add_header('User-Agent', 'Python-Test')
    
    print(f"     Opening: {stream_url}")
    print(f"     Timeout: 10 seconds")
    
    response = urllib.request.urlopen(req, timeout=10)
    
    print(f"     ✅ HTTP {response.getcode()}")
    print(f"     Content-Type: {response.headers.get('Content-Type', 'N/A')}")
    
    # Read first chunk
    chunk = response.read(2048)
    print(f"     ✅ Read {len(chunk)} bytes")
    
    if b'\xff\xd8' in chunk:
        print("     ✅ JPEG data detected!")
    
    response.close()
    
    print()
    print("="*70)
    print("✅ ESP32-CAM STREAM IS WORKING!")
    print("="*70)
    print()
    print("You can now run: python fire_detect_esp32_ultimate.py")
    
except urllib.error.HTTPError as e:
    print(f"     ❌ HTTP Error {e.code}: {e.reason}")
    sys.exit(1)
except urllib.error.URLError as e:
    print(f"     ❌ URL Error: {e.reason}")
    
    if "timed out" in str(e.reason).lower():
        print()
        print("⚠️  TIMEOUT - ESP32-CAM not responding!")
        print()
        print("Debugging steps:")
        print("  1. Check Arduino Serial Monitor for errors")
        print("  2. Look for 'Stream server started on port 81' message")
        print("  3. Verify ESP32-CAM is not in crash loop")
        print("  4. Test in browser: " + stream_url)
        print("  5. Try power cycling ESP32-CAM")
    
    sys.exit(1)
except socket.timeout:
    print("     ❌ Socket timeout after 10 seconds")
    print()
    print("⚠️  ESP32-CAM is not responding to stream requests!")
    print()
    print("This usually means:")
    print("  - Stream server is not running on ESP32-CAM")
    print("  - ESP32-CAM is frozen/crashed")
    print("  - Wrong sketch uploaded (check Arduino code)")
    sys.exit(1)
except Exception as e:
    print(f"     ❌ Error: {e}")
    print(f"     Type: {type(e).__name__}")
    sys.exit(1)
