"""
Advanced Gemini API Test with Image
Test fire detection dengan gambar sample
"""

import requests
import json
import cv2
import numpy as np
import base64

# Config
API_KEY = "AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

print("="*70)
print("🔥 ADVANCED GEMINI API TEST - WITH IMAGE")
print("="*70)

# Test 1: Simple text (REST format yang benar)
print("\n📝 Test 1: Simple text (REST format dari dokumentasi)...")
try:
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": "Explain how AI works in a few words"
                    }
                ]
            }
        ]
    }
    
    response = requests.post(
        API_URL,
        headers={
            "x-goog-api-key": API_KEY,
            "Content-Type": "application/json"
        },
        json=payload,
        timeout=10
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        resp_json = response.json()
        print(f"✅ Response structure:")
        print(f"   Keys: {list(resp_json.keys())}")
        
        if "candidates" in resp_json:
            print(f"   Candidates: {len(resp_json['candidates'])}")
            candidate = resp_json["candidates"][0]
            print(f"   Candidate keys: {list(candidate.keys())}")
            
            if "content" in candidate:
                content = candidate["content"]
                print(f"   Content keys: {list(content.keys())}")
                
                if "parts" in content:
                    print(f"   Parts count: {len(content['parts'])}")
                    text = content["parts"][0].get("text", "")
                    print(f"   ✅ Text: {text[:100]}")
    else:
        print(f"❌ Error: {response.text[:300]}")
        
except Exception as e:
    print(f"❌ ERROR: {type(e).__name__}: {e}")

# Test 2: Create sample fire image
print("\n🎨 Test 2: Creating sample fire image...")
try:
    # Create 400x400 image with fire-like colors
    img = np.zeros((400, 400, 3), dtype=np.uint8)
    
    # Draw flame-like shapes
    # Bottom red
    cv2.ellipse(img, (200, 350), (150, 100), 0, 0, 180, (0, 0, 255), -1)
    # Middle orange
    cv2.ellipse(img, (200, 300), (120, 80), 0, 0, 180, (0, 128, 255), -1)
    # Top yellow
    cv2.ellipse(img, (200, 250), (90, 60), 0, 0, 180, (0, 255, 255), -1)
    # White hot center
    cv2.circle(img, (200, 280), 30, (255, 255, 255), -1)
    
    # Blur to make it more flame-like
    img = cv2.GaussianBlur(img, (15, 15), 0)
    
    # Encode to base64
    _, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    img_b64 = base64.b64encode(buf).decode()
    
    print(f"✅ Sample image created: 400x400 px")
    print(f"   Base64 length: {len(img_b64)} chars")
    
except Exception as e:
    print(f"❌ Image creation error: {e}")
    img_b64 = None

# Test 3: Send image to Gemini (REST format dengan inline_data)
if img_b64:
    print("\n🔥 Test 3: Fire detection with image...")
    try:
        prompt = """Analyze this image for fire/flame. Respond in JSON format only:
{
  "is_fire": true/false,
  "confidence": 0.0-1.0,
  "reason": "brief explanation"
}"""

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        },
                        {
                            "inline_data": {
                                "mime_type": "image/jpeg",
                                "data": img_b64
                            }
                        }
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 500
            }
        }
        
        print("📤 Sending request to Gemini...")
        response = requests.post(
            API_URL,
            headers={
                "x-goog-api-key": API_KEY,
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=30
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            resp_json = response.json()
            
            # Robust parsing
            try:
                candidate = resp_json["candidates"][0]
                content = candidate["content"]
                parts = content["parts"]
                text = parts[0]["text"]
                
                print(f"✅ Raw response:\n{text}\n")
                
                # Parse JSON
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()
                
                data = json.loads(text)
                print(f"📊 Parsed result:")
                print(f"   is_fire: {data.get('is_fire')}")
                print(f"   confidence: {data.get('confidence')}")
                print(f"   reason: {data.get('reason')}")
                
            except KeyError as e:
                print(f"❌ KeyError: {e}")
                print(f"   Response structure: {json.dumps(resp_json, indent=2)[:500]}")
            except json.JSONDecodeError as e:
                print(f"❌ JSON parse error: {e}")
                print(f"   Raw text: {text}")
        else:
            print(f"❌ HTTP Error: {response.text[:500]}")
            
    except Exception as e:
        print(f"❌ ERROR: {type(e).__name__}: {e}")

# Test 4: Check API quota/limits
print("\n📊 Test 4: API Info...")
try:
    # Multiple quick requests to check rate limit
    print("Testing rate limit (3 quick requests)...")
    for i in range(3):
        payload = {
            "contents": [{"parts": [{"text": f"Test {i+1}"}]}]
        }
        response = requests.post(
            API_URL,
            headers={
                "x-goog-api-key": API_KEY,
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=5
        )
        print(f"   Request {i+1}: HTTP {response.status_code}")
        
except Exception as e:
    print(f"❌ Rate limit test error: {e}")

print("\n" + "="*70)
print("🏁 TEST COMPLETE")
print("="*70)

print("\n💡 DIAGNOSIS:")
print("✅ If all tests passed → Gemini API working perfectly")
print("❌ If 'parts' error → Check response structure in Test 1")
print("❌ If JSON error → Check response format in Test 3")
print("⚠️  If HTTP 429 → Rate limit exceeded, wait 1 minute")
print("⚠️  If timeout → Increase timeout or check internet")
