"""
ESP32-CAM Endpoint Discovery
Tests different endpoints to find which one works
"""
import urllib.request
import socket

ip = "10.185.89.219"

endpoints = [
    "/",
    "/stream",
    "/capture",
    "/status",
    "/led",
]

ports = [80, 81]

print("\n" + "="*70)
print("🔍 ESP32-CAM ENDPOINT DISCOVERY")
print("="*70)
print(f"Target IP: {ip}")
print()

for port in ports:
    print(f"\n📡 Testing PORT {port}:")
    print("-" * 70)
    
    for endpoint in endpoints:
        url = f"http://{ip}:{port}{endpoint}"
        
        try:
            req = urllib.request.Request(url)
            req.add_header('User-Agent', 'Python-Discovery')
            
            response = urllib.request.urlopen(req, timeout=5)
            status = response.getcode()
            content_type = response.headers.get('Content-Type', 'N/A')
            
            # Read small chunk
            chunk = response.read(100)
            response.close()
            
            print(f"  ✅ {endpoint:15} → HTTP {status} ({content_type[:40]})")
            
        except urllib.error.HTTPError as e:
            print(f"  ⚠️  {endpoint:15} → HTTP {e.code} {e.reason}")
        except urllib.error.URLError as e:
            if "timed out" in str(e.reason).lower():
                print(f"  ❌ {endpoint:15} → TIMEOUT")
            else:
                print(f"  ❌ {endpoint:15} → {str(e.reason)[:50]}")
        except socket.timeout:
            print(f"  ❌ {endpoint:15} → TIMEOUT")
        except Exception as e:
            print(f"  ❌ {endpoint:15} → {type(e).__name__}")

print()
print("="*70)
print("Discovery complete!")
