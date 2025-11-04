"""
Debug Gemini Response Structure
"""

import requests
import json
import cv2
import numpy as np
import base64

API_KEY = "AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

print("="*70)
print("🔍 GEMINI RESPONSE STRUCTURE DEBUG")
print("="*70)

# Create simple test image
img = np.zeros((300, 300, 3), dtype=np.uint8)
cv2.circle(img, (150, 150), 80, (0, 0, 255), -1)
_, buf = cv2.imencode('.jpg', img)
img_b64 = base64.b64encode(buf).decode()

print(f"\n📤 Sending test request with image...")

payload = {
    "contents": [{
        "parts": [
            {"text": "What do you see? Respond in one sentence."},
            {"inline_data": {"mime_type": "image/jpeg", "data": img_b64}}
        ]
    }]
}

response = requests.post(
    API_URL,
    headers={
        "x-goog-api-key": API_KEY,
        "Content-Type": "application/json"
    },
    json=payload,
    timeout=30
)

print(f"Status: {response.status_code}\n")

if response.status_code == 200:
    resp_json = response.json()
    
    # Print FULL response structure
    print("📋 FULL RESPONSE:")
    print(json.dumps(resp_json, indent=2))
    
    print("\n" + "="*70)
    print("📊 STRUCTURE ANALYSIS:")
    print("="*70)
    
    # Navigate structure
    if "candidates" in resp_json:
        print(f"✅ candidates: {len(resp_json['candidates'])} items")
        
        candidate = resp_json["candidates"][0]
        print(f"   Candidate [0] keys: {list(candidate.keys())}")
        
        if "content" in candidate:
            content = candidate["content"]
            print(f"   ✅ content keys: {list(content.keys())}")
            
            if "parts" in content:
                parts = content["parts"]
                print(f"   ✅ parts: {len(parts)} items")
                print(f"      Part [0] keys: {list(parts[0].keys())}")
                
                if "text" in parts[0]:
                    text = parts[0]["text"]
                    print(f"      ✅ text: {text}")
            else:
                print(f"   ❌ NO 'parts' in content!")
                print(f"      Content: {content}")
                
                # Check if there's 'role' but no 'parts'
                if "role" in content and "parts" not in content:
                    print(f"\n⚠️  ISSUE FOUND:")
                    print(f"      Content only has 'role': {content['role']}")
                    print(f"      Missing 'parts' array!")
                    print(f"\n🔍 Checking finishReason...")
                    if "finishReason" in candidate:
                        print(f"      finishReason: {candidate['finishReason']}")
else:
    print(f"❌ HTTP Error: {response.text}")
