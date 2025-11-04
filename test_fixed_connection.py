"""
Test the fixed connection method
Simulates what fire_detect_esp32_ultimate.py does
"""
import urllib.request
import socket

esp32_ip = "10.185.89.219"
stream_url = f"http://{esp32_ip}:81/stream"

print("\n" + "="*70)
print("🔍 TESTING FIXED CONNECTION METHOD")
print("="*70)
print(f"IP: {esp32_ip}")
print(f"Stream URL: {stream_url}")
print()

print(f"🔍 Testing connection...")

try:
    # First test: Can we reach port 81?
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    result = sock.connect_ex((esp32_ip, 81))
    sock.close()
    
    if result != 0:
        raise ConnectionError(f"Port 81 not accessible (code: {result})")
    
    print("✅ Port 81 accessible!")
    
    # Second test: Can we get HTTP response headers?
    req = urllib.request.Request(stream_url)
    req.add_header('User-Agent', 'Python-FireDetection/1.0')
    
    test_stream = urllib.request.urlopen(req, timeout=5)
    
    # Read only headers, not full stream
    content_type = test_stream.headers.get('Content-Type', '')
    
    if 'multipart' in content_type.lower() or 'boundary' in content_type.lower():
        print("✅ MJPEG stream detected!")
        test_stream.close()
    else:
        # Try to read a small chunk to verify
        chunk = test_stream.read(1024)
        test_stream.close()
        
        if b'\xff\xd8' in chunk:  # JPEG magic bytes
            print("✅ JPEG data detected!")
        else:
            raise ValueError(f"Unexpected content type: {content_type}")
    
    print("✅ Stream accessible!")
    print()
    print("="*70)
    print("✅ CONNECTION TEST PASSED!")
    print("="*70)
    print()
    print("You can now run: python fire_detect_esp32_ultimate.py")

except socket.timeout:
    print(f"❌ Cannot access stream: connection timeout")
    print()
    print("Troubleshooting:")
    print("1. Check ESP32-CAM is powered on")
    print("2. Verify IP address is correct")
    print("3. Make sure port 81 is accessible")
    print("4. Try opening in browser: " + stream_url)
    print("5. Check Arduino Serial Monitor for errors")
    exit(1)
    
except Exception as e:
    print(f"❌ Cannot access stream: {e}")
    print()
    print("Troubleshooting:")
    print("1. Check ESP32-CAM is powered on")
    print("2. Verify IP address is correct")
    print("3. Make sure port 81 is accessible")
    print("4. Try opening in browser: " + stream_url)
    exit(1)
