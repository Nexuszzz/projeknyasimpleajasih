"""
Test Gemini API Connection
Untuk memastikan API key dan koneksi berfungsi
"""

import requests
import json

# Config
API_KEY = "AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

print("="*60)
print("🔥 GEMINI API CONNECTION TEST")
print("="*60)

# Test 1: Simple text
print("\n📝 Test 1: Simple text generation...")
try:
    response = requests.post(
        API_URL,
        headers={
            "x-goog-api-key": API_KEY,
            "Content-Type": "application/json"
        },
        json={
            "contents": [{
                "parts": [{"text": "Say 'Hello, I am working!' in one sentence"}]
            }]
        },
        timeout=10
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        try:
            text = data['candidates'][0]['content']['parts'][0]['text']
            print(f"✅ SUCCESS! Response: {text}")
        except:
            print(f"✅ HTTP 200 but unexpected format: {data}")
    else:
        print(f"❌ FAILED! Response: {response.text[:500]}")
        
except requests.exceptions.Timeout:
    print("❌ TIMEOUT! Check internet connection")
except requests.exceptions.ConnectionError:
    print("❌ CONNECTION ERROR! Check internet/firewall")
except Exception as e:
    print(f"❌ ERROR: {e}")

# Test 2: Fire detection prompt
print("\n🔥 Test 2: Fire detection prompt...")
try:
    prompt = """You are a fire detection AI. Is there fire in this description?
    
Description: "Orange and yellow flames with flickering pattern, high luminosity, irregular shape"

Respond with JSON only:
{
  "is_fire": true/false,
  "confidence": 0.0-1.0,
  "reason": "brief explanation"
}"""

    response = requests.post(
        API_URL,
        headers={
            "x-goog-api-key": API_KEY,
            "Content-Type": "application/json"
        },
        json={
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 500
            }
        },
        timeout=10
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        try:
            text = data['candidates'][0]['content']['parts'][0]['text']
            print(f"✅ SUCCESS! Response:\n{text}")
            
            # Try parse JSON
            import re
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group())
                print(f"\n📊 Parsed JSON:")
                print(f"   is_fire: {parsed.get('is_fire')}")
                print(f"   confidence: {parsed.get('confidence')}")
                print(f"   reason: {parsed.get('reason')}")
        except Exception as e:
            print(f"⚠️  Parse error: {e}")
            print(f"Raw response: {data}")
    else:
        print(f"❌ FAILED! Response: {response.text[:500]}")
        
except Exception as e:
    print(f"❌ ERROR: {e}")

print("\n" + "="*60)
print("🏁 TEST COMPLETE")
print("="*60)

# Recommendation
print("\n💡 RECOMMENDATIONS:")
print("1. If both tests passed → Gemini API is working!")
print("2. If timeout → Check internet connection")
print("3. If HTTP 403/401 → Check API key")
print("4. If HTTP 429 → Rate limit, wait a moment")
print("5. If other error → Check firewall/proxy settings")
