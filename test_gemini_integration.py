"""
Test Gemini Integration dalam Fire Detection System
Simulasi deteksi api dengan Gemini verification
"""

import cv2
import numpy as np
import base64
import requests
import json
import time

# Config
API_KEY = "AIzaSyBFSMHncnK-G9OxjPE90H7wnYGkpGOcdEw"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

print("="*70)
print("🔥 FIRE DETECTION GEMINI INTEGRATION TEST")
print("="*70)

def create_fire_image():
    """Create realistic fire image for testing"""
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Background (dark)
    img[:] = (20, 20, 20)
    
    # Fire region (center)
    cx, cy = 320, 300
    
    # Draw flame layers
    cv2.ellipse(img, (cx, cy+50), (100, 80), 0, 0, 180, (0, 0, 200), -1)   # Red base
    cv2.ellipse(img, (cx, cy+20), (80, 60), 0, 0, 180, (0, 100, 255), -1)   # Orange
    cv2.ellipse(img, (cx, cy), (60, 40), 0, 0, 180, (0, 200, 255), -1)      # Yellow
    cv2.circle(img, (cx, cy), 20, (150, 255, 255), -1)                      # White center
    
    # Add some noise/flicker
    noise = np.random.randint(-30, 30, img.shape, dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    # Blur for realistic flame
    img = cv2.GaussianBlur(img, (21, 21), 0)
    
    return img

def verify_fire_gemini(roi, yolo_conf=0.85):
    """
    Verify fire dengan Gemini API (sesuai implementasi di fire_detect_ultimate_v2.py)
    """
    try:
        print(f"\n🔍 Verifying fire region (YOLO conf: {yolo_conf:.2f})...")
        
        # Preprocessing (sama seperti di code)
        h, w = roi.shape[:2]
        
        if w > 800 or h > 800:
            scale = min(800/w, 800/h)
            roi = cv2.resize(roi, (int(w*scale), int(h*scale)), interpolation=cv2.INTER_LANCZOS4)
        elif w < 200 or h < 200:
            scale = max(200/w, 200/h)
            roi = cv2.resize(roi, (int(w*scale), int(h*scale)), interpolation=cv2.INTER_CUBIC)
        
        print(f"   Image size: {roi.shape[1]}x{roi.shape[0]} px")
        
        # Encode
        _, buf = cv2.imencode('.jpg', roi, [cv2.IMWRITE_JPEG_QUALITY, 95])
        img_b64 = base64.b64encode(buf).decode()
        print(f"   Base64 length: {len(img_b64)} chars")
        
        # Enhanced prompt (sama seperti di code)
        prompt = f"""You are an expert fire detection AI. Analyze this image for REAL FIRE/FLAME.

YOLO Detection Confidence: {yolo_conf:.2f}

Criteria for REAL FIRE:
✓ Orange/yellow/red flames with distinct flickering pattern
✓ Bright luminous regions with high saturation
✓ Irregular, dynamic shapes
✓ Heat distortion or smoke nearby

NOT FIRE:
✗ Sunlight, reflections, or artificial lights
✗ Orange/red objects (clothing, furniture, decorations)
✗ Screen displays showing fire
✗ Static orange/red patterns

Respond in JSON format ONLY:
{{
  "is_fire": true/false,
  "confidence": 0.0-1.0,
  "reason": "brief explanation",
  "fire_characteristics": ["list of fire traits observed"],
  "false_positive_factors": ["list of reasons if not fire"]
}}"""

        # Payload (REST format yang benar)
        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/jpeg", "data": img_b64}}
                ]
            }],
            "generationConfig": {
                "temperature": 0.3,
                "topK": 20,
                "topP": 0.8,
                "maxOutputTokens": 512
            }
        }
        
        print(f"   📤 Sending to Gemini API...")
        start = time.time()
        
        response = requests.post(
            API_URL,
            headers={
                "x-goog-api-key": API_KEY,
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=30
        )
        
        elapsed = time.time() - start
        print(f"   ⏱️  Response time: {elapsed:.2f}s")
        print(f"   📥 HTTP Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   ❌ API Error: {response.text[:200]}")
            return None
        
        # Parse response (robust error handling)
        resp_json = response.json()
        
        # Debug: Print structure
        print(f"   📋 Response keys: {list(resp_json.keys())}")
        
        if "candidates" not in resp_json:
            print(f"   ❌ No candidates in response")
            return None
        
        candidate = resp_json["candidates"][0]
        print(f"   📋 Candidate keys: {list(candidate.keys())}")
        
        if "content" not in candidate:
            print(f"   ❌ No content in candidate")
            return None
        
        content = candidate["content"]
        print(f"   📋 Content keys: {list(content.keys())}")
        
        if "parts" not in content:
            print(f"   ❌ No parts in content")
            return None
        
        parts = content["parts"]
        print(f"   📋 Parts count: {len(parts)}")
        
        text = parts[0].get("text", "")
        
        if not text:
            print(f"   ❌ Empty text in response")
            return None
        
        print(f"\n   📄 Raw response:\n{text}\n")
        
        # Parse JSON
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
        
        data = json.loads(text)
        
        # Extract data
        is_fire = data.get("is_fire", False)
        conf = float(data.get("confidence", 0.0))
        reason = data.get("reason", "")
        characteristics = data.get("fire_characteristics", [])
        false_factors = data.get("false_positive_factors", [])
        
        print(f"   📊 Parsed Result:")
        print(f"      is_fire: {is_fire}")
        print(f"      confidence: {conf:.2f}")
        print(f"      reason: {reason}")
        if characteristics:
            print(f"      characteristics: {characteristics}")
        if false_factors:
            print(f"      false_factors: {false_factors}")
        
        # Verification threshold
        if is_fire and conf >= 0.65:
            print(f"\n   ✅ VERIFIED: Real fire detected (conf ≥ 0.65)")
            return "verified", conf, reason
        else:
            print(f"\n   ❌ REJECTED: Not fire or low confidence")
            return "rejected", conf, reason
    
    except KeyError as e:
        print(f"   ❌ KeyError: Missing key '{e}' in response")
        return None
    except json.JSONDecodeError as e:
        print(f"   ❌ JSON parse error: {e}")
        return None
    except Exception as e:
        print(f"   ❌ ERROR: {type(e).__name__}: {e}")
        return None

# Test 1: Create fire image
print("\n🎨 Creating test fire image...")
fire_img = create_fire_image()
print(f"✅ Fire image created: {fire_img.shape[1]}x{fire_img.shape[0]} px")

# Save for inspection
cv2.imwrite("test_fire_sample.jpg", fire_img)
print(f"💾 Saved to: test_fire_sample.jpg")

# Test 2: Verify with Gemini
print("\n" + "="*70)
result = verify_fire_gemini(fire_img, yolo_conf=0.85)
print("="*70)

if result:
    status, conf, reason = result
    print(f"\n🏁 FINAL RESULT:")
    print(f"   Status: {status.upper()}")
    print(f"   Confidence: {conf:.2f}")
    print(f"   Reason: {reason}")
    
    if status == "verified":
        print(f"\n✅ SUCCESS: Gemini integration working perfectly!")
        print(f"   Flow: YOLO → Gemini → Verified ✓")
    else:
        print(f"\n⚠️  REJECTED: Gemini said not fire")
        print(f"   This is expected behavior if image doesn't look real enough")
else:
    print(f"\n❌ FAILED: Gemini verification error")
    print(f"   Check error messages above for diagnosis")

print("\n" + "="*70)
print("💡 RECOMMENDATIONS:")
print("1. If verified → Gemini working, integrate to main code")
print("2. If rejected → Normal, synthetic image might not look real")
print("3. If error → Check error message for specific issue")
print("4. Test with REAL fire image from ESP32-CAM for best results")
