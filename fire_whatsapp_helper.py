"""
WhatsApp Photo Upload Helper for Fire Detection System
-------------------------------------------------------
Helper module untuk mengirim foto deteksi api ke WhatsApp via Proxy Server.

Usage dalam fire detection script:
    from fire_whatsapp_helper import send_fire_photo_to_whatsapp
    
    if fire_detected:
        send_fire_photo_to_whatsapp(
            frame=frame,
            confidence=conf,
            bbox=bbox,
            camera_ip="10.148.218.219",
            gemini_score=gemini_score,
            gemini_verified=gemini_verified
        )
"""

import requests
import cv2
import json
import os
import tempfile
from typing import Optional, Tuple, List
from datetime import datetime


class WhatsAppFirePhotoSender:
    """Handler untuk mengirim foto fire detection ke WhatsApp"""
    
    def __init__(self, proxy_url: str = "http://localhost:8080"):
        """
        Initialize sender
        
        Args:
            proxy_url: URL proxy server (default: http://localhost:8080)
        """
        self.proxy_url = proxy_url.rstrip('/')
        self.api_endpoint = f"{self.proxy_url}/api/fire-detection"
        self.last_sent_time = 0
        self.cooldown = 60  # 60 seconds cooldown
        
    def can_send(self) -> bool:
        """
        Check apakah bisa kirim (cooldown check)
        
        Returns:
            True jika sudah melewati cooldown period
        """
        import time
        current_time = time.time()
        if current_time - self.last_sent_time >= self.cooldown:
            return True
        return False
    
    def send_fire_photo(
        self,
        frame,  # numpy array (OpenCV frame)
        confidence: float,
        bbox: List[float],  # [x1, y1, x2, y2]
        camera_ip: str,
        camera_id: str = "esp32cam_lab",
        yolo_model: str = "yolov8n",
        gemini_score: Optional[float] = None,
        gemini_verified: bool = False,
        gemini_reason: Optional[str] = None,
        draw_bbox: bool = True
    ) -> Tuple[bool, str]:
        """
        Kirim foto fire detection ke WhatsApp via proxy server
        
        Args:
            frame: OpenCV frame (numpy array BGR)
            confidence: YOLO confidence score (0.0 - 1.0)
            bbox: Bounding box [x1, y1, x2, y2]
            camera_ip: IP address kamera (e.g., "10.148.218.219")
            camera_id: ID kamera (default: "esp32cam_lab")
            yolo_model: Model YOLO yang digunakan (default: "yolov8n")
            gemini_score: Gemini AI verification score (optional)
            gemini_verified: Apakah sudah verified by Gemini (default: False)
            gemini_reason: Alasan verifikasi Gemini (optional)
            draw_bbox: Gambar bounding box di foto (default: True)
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        import time
        
        # Check cooldown
        if not self.can_send():
            remaining = self.cooldown - (time.time() - self.last_sent_time)
            return False, f"Cooldown active. Wait {remaining:.0f}s"
        
        try:
            # Copy frame untuk tidak modify original
            frame_copy = frame.copy()
            
            # Draw bounding box if requested
            if draw_bbox and bbox:
                x1, y1, x2, y2 = map(int, bbox)
                color = (0, 0, 255)  # Red
                thickness = 3
                
                # Draw rectangle
                cv2.rectangle(frame_copy, (x1, y1), (x2, y2), color, thickness)
                
                # Add label
                label = f"Fire {confidence*100:.1f}%"
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.8
                font_thickness = 2
                
                # Get text size for background
                (text_width, text_height), baseline = cv2.getTextSize(
                    label, font, font_scale, font_thickness
                )
                
                # Draw background rectangle for text
                cv2.rectangle(
                    frame_copy,
                    (x1, y1 - text_height - 10),
                    (x1 + text_width, y1),
                    color,
                    -1
                )
                
                # Draw text
                cv2.putText(
                    frame_copy,
                    label,
                    (x1, y1 - 5),
                    font,
                    font_scale,
                    (255, 255, 255),
                    font_thickness
                )
                
                # Add timestamp
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cv2.putText(
                    frame_copy,
                    timestamp,
                    (10, frame_copy.shape[0] - 10),
                    font,
                    0.6,
                    (0, 255, 0),
                    2
                )
            
            # Save frame to temporary file
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
                temp_path = tmp.name
                # Encode dengan quality tinggi
                encode_params = [cv2.IMWRITE_JPEG_QUALITY, 90]
                cv2.imwrite(temp_path, frame_copy, encode_params)
            
            # Prepare multipart form data
            with open(temp_path, 'rb') as f:
                files = {'snapshot': ('fire_detection.jpg', f, 'image/jpeg')}
                
                data = {
                    'confidence': str(confidence),
                    'bbox': json.dumps(bbox),
                    'cameraIp': camera_ip,
                    'cameraId': camera_id,
                    'yoloModel': yolo_model,
                }
                
                # Add Gemini data if available
                if gemini_score is not None:
                    data['geminiScore'] = str(gemini_score)
                if gemini_verified:
                    data['geminiVerified'] = 'true'
                if gemini_reason:
                    data['geminiReason'] = gemini_reason
                
                # Send POST request
                response = requests.post(
                    self.api_endpoint,
                    files=files,
                    data=data,
                    timeout=10
                )
            
            # Cleanup temp file
            try:
                os.unlink(temp_path)
            except:
                pass
            
            # Check response
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    self.last_sent_time = time.time()
                    detection_id = result.get('detection', {}).get('id', 'unknown')
                    return True, f"Photo sent successfully! ID: {detection_id}"
                else:
                    return False, f"API error: {result.get('error', 'Unknown error')}"
            else:
                return False, f"HTTP {response.status_code}: {response.text}"
                
        except requests.exceptions.ConnectionError:
            return False, f"Connection error: Cannot reach proxy server at {self.proxy_url}"
        except requests.exceptions.Timeout:
            return False, "Request timeout (>10s)"
        except Exception as e:
            return False, f"Error: {str(e)}"


# Global singleton instance
_sender = None

def get_sender(proxy_url: str = "http://localhost:8080") -> WhatsAppFirePhotoSender:
    """
    Get atau create singleton sender instance
    
    Args:
        proxy_url: URL proxy server
        
    Returns:
        WhatsAppFirePhotoSender instance
    """
    global _sender
    if _sender is None:
        _sender = WhatsAppFirePhotoSender(proxy_url)
    return _sender


def send_fire_photo_to_whatsapp(
    frame,
    confidence: float,
    bbox: List[float],
    camera_ip: str,
    camera_id: str = "esp32cam_lab",
    yolo_model: str = "yolov8n",
    gemini_score: Optional[float] = None,
    gemini_verified: bool = False,
    gemini_reason: Optional[str] = None,
    draw_bbox: bool = True,
    proxy_url: str = "http://localhost:8080"
) -> Tuple[bool, str]:
    """
    Convenience function untuk kirim foto fire detection ke WhatsApp
    
    Args:
        frame: OpenCV frame (numpy array)
        confidence: YOLO confidence (0.0-1.0)
        bbox: Bounding box [x1, y1, x2, y2]
        camera_ip: IP kamera
        camera_id: ID kamera (default: "esp32cam_lab")
        yolo_model: Model YOLO yang digunakan (default: "yolov8n")
        gemini_score: Gemini AI score (optional)
        gemini_verified: Verified by Gemini (default: False)
        gemini_reason: Gemini reason (optional)
        draw_bbox: Draw bounding box (default: True)
        proxy_url: Proxy server URL (default: http://localhost:8080)
        
    Returns:
        Tuple[bool, str]: (success, message)
        
    Example:
        >>> if fire_detected:
        ...     success, msg = send_fire_photo_to_whatsapp(
        ...         frame=frame,
        ...         confidence=0.89,
        ...         bbox=[200, 150, 400, 350],
        ...         camera_ip="10.148.218.219",
        ...         yolo_model="yolov8s"
        ...     )
        ...     if success:
        ...         print(f"✅ {msg}")
        ...     else:
        ...         print(f"❌ {msg}")
    """
    sender = get_sender(proxy_url)
    return sender.send_fire_photo(
        frame=frame,
        confidence=confidence,
        bbox=bbox,
        camera_ip=camera_ip,
        camera_id=camera_id,
        yolo_model=yolo_model,
        gemini_score=gemini_score,
        gemini_verified=gemini_verified,
        gemini_reason=gemini_reason,
        draw_bbox=draw_bbox
    )


# Example usage
if __name__ == "__main__":
    """Test script dengan dummy image"""
    import numpy as np
    
    print("🧪 Testing WhatsApp Fire Photo Sender...")
    print("=" * 60)
    
    # Create dummy fire image
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Draw red "fire" rectangle
    cv2.rectangle(img, (200, 150), (400, 350), (0, 0, 255), -1)
    
    # Add text
    cv2.putText(
        img,
        'TEST FIRE DETECTION',
        (150, 250),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2
    )
    
    # Test send
    print("\n📤 Sending test fire photo to WhatsApp...")
    success, message = send_fire_photo_to_whatsapp(
        frame=img,
        confidence=0.89,
        bbox=[200, 150, 400, 350],
        camera_ip="10.148.218.219",
        camera_id="esp32cam_test",
        yolo_model="yolov8n_test",
        gemini_score=0.92,
        gemini_verified=True,
        gemini_reason="Red flame pattern with high temperature signature"
    )
    
    print("\n" + "=" * 60)
    if success:
        print(f"✅ SUCCESS: {message}")
        print("\n📱 Check WhatsApp! Recipients should receive:")
        print("   - Photo dengan bounding box merah")
        print("   - Caption lengkap dengan data deteksi")
        print("   - Gemini verification badge")
    else:
        print(f"❌ FAILED: {message}")
        print("\n🔧 Troubleshooting:")
        print("   1. Check proxy server running: http://localhost:8080/health")
        print("   2. Check WhatsApp server connected")
        print("   3. Check recipients.json configured")
    print("=" * 60)
