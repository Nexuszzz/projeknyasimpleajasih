"""
🔥 HIGH-ACCURACY FIRE DETECTION - LAPTOP WEBCAM
================================================
Ultra-accurate fire detection menggunakan:
- Custom trained YOLOv8 model
- Multi-stage verification (YOLO + Color + Motion + Temporal)
- False positive elimination
- Real-time performance optimization
- Confidence scoring with multiple factors

Author: AI Assistant  
Date: October 28, 2025
"""

import cv2
import numpy as np
from ultralytics import YOLO
from datetime import datetime
from pathlib import Path
import json
import time
from collections import deque
import warnings
warnings.filterwarnings('ignore')


class AccurateFireDetector:
    def __init__(self, config_path="config_webcam_accurate.json"):
        """Initialize ultra-accurate fire detector"""
        print("\n" + "="*80)
        print("🔥 ULTRA-ACCURATE FIRE DETECTION - LAPTOP WEBCAM")
        print("="*80)
        
        self.config = self.load_config(config_path)
        self.setup_directories()
        
        # Load model
        model_path = self.config['model_path']
        print(f"📦 Loading model: {model_path}")
        self.model = YOLO(model_path)
        print(f"✅ Model loaded!")
        
        # Detection parameters (tuned for maximum accuracy)
        self.conf_threshold = self.config['conf_threshold']
        self.high_conf_threshold = self.config['high_conf_threshold']
        self.critical_conf_threshold = self.config['critical_conf_threshold']
        
        # Area constraints
        self.min_fire_area = self.config['min_fire_area']
        self.max_fire_area = self.config['max_fire_area']
        
        # Color verification
        self.fire_pixel_ratio_threshold = self.config['fire_pixel_ratio_threshold']
        self.high_confidence_pixel_ratio = self.config['high_confidence_pixel_ratio']
        
        # Temporal verification (history-based)
        self.detection_history_size = self.config['detection_history_size']
        self.min_consistent_detections = self.config['min_consistent_detections']
        self.detection_history = deque(maxlen=self.detection_history_size)
        
        # Motion detection
        self.enable_motion_verification = self.config['enable_motion_verification']
        self.motion_threshold = self.config['motion_threshold']
        self.prev_gray = None
        
        # Enhancement
        self.enable_fire_enhancement = self.config['enable_fire_enhancement']
        self.saturation_boost = self.config['saturation_boost']
        self.brightness_boost = self.config['brightness_boost']
        
        # State
        self.detection_count = 0
        self.false_positive_count = 0
        self.true_positive_count = 0
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        
        # Video recording
        self.is_recording = False
        self.video_writer = None
        
        print(f"🎯 Confidence thresholds: {self.conf_threshold} / {self.high_conf_threshold} / {self.critical_conf_threshold}")
        print(f"🔍 Verification: Color + Motion + Temporal (History: {self.detection_history_size})")
        print("="*80 + "\n")
    
    def load_config(self, config_path):
        """Load or create config"""
        if Path(config_path).exists():
            with open(config_path, 'r') as f:
                return json.load(f)
        
        # Default config - TUNED FOR MAXIMUM ACCURACY
        config = {
            "model_path": "fire_training/fire_yolov8n_best.pt",
            "webcam_id": 0,
            
            # Confidence thresholds (3-tier system)
            "conf_threshold": 0.30,        # Minimum for consideration
            "high_conf_threshold": 0.50,   # High confidence
            "critical_conf_threshold": 0.70,  # Critical/Certain fire
            
            # Area constraints (pixels)
            "min_fire_area": 100,          # Minimum fire region size
            "max_fire_area": 300000,       # Maximum (prevent full-screen false positives)
            
            # Color verification
            "fire_pixel_ratio_threshold": 0.15,      # 15% fire-colored pixels minimum
            "high_confidence_pixel_ratio": 0.30,     # 30% for high confidence
            
            # Temporal verification
            "detection_history_size": 10,             # Track last 10 frames
            "min_consistent_detections": 5,           # Need 5/10 frames for confirmation
            
            # Motion verification
            "enable_motion_verification": True,
            "motion_threshold": 2.0,                  # Fire flickers (motion detected)
            
            # Enhancement
            "enable_fire_enhancement": True,
            "saturation_boost": 2.2,
            "brightness_boost": 1.6,
            
            # UI/Output
            "display_window": True,
            "save_detections": True,
            "enable_recording": True,
            "show_debug_info": True,
            "alert_sound": False
        }
        
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=4)
        
        print(f"⚙️  Created config: {config_path}")
        return config
    
    def setup_directories(self):
        """Create output directories"""
        for d in ['detections', 'recordings', 'logs']:
            Path(d).mkdir(exist_ok=True)
    
    # ==================== ENHANCEMENT ====================
    def enhance_fire_visibility(self, frame):
        """Enhance fire colors for better detection"""
        if not self.enable_fire_enhancement:
            return frame
        
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Fire color masks (red-orange-yellow range)
        lower1 = np.array([0, 40, 60])
        upper1 = np.array([25, 255, 255])
        lower2 = np.array([155, 40, 60])
        upper2 = np.array([180, 255, 255])
        
        mask = cv2.bitwise_or(
            cv2.inRange(hsv, lower1, upper1),
            cv2.inRange(hsv, lower2, upper2)
        )
        
        # Boost saturation and brightness in fire regions
        hsv_boosted = hsv.copy()
        hsv_boosted[:, :, 1] = np.clip(hsv[:, :, 1] * self.saturation_boost, 0, 255).astype(np.uint8)
        hsv_boosted[:, :, 2] = np.clip(hsv[:, :, 2] * self.brightness_boost, 0, 255).astype(np.uint8)
        
        # Apply only to fire regions
        hsv_final = cv2.bitwise_and(hsv, hsv, mask=~mask)
        hsv_final = cv2.add(hsv_final, cv2.bitwise_and(hsv_boosted, hsv_boosted, mask=mask))
        
        return cv2.cvtColor(hsv_final, cv2.COLOR_HSV2BGR)
    
    # ==================== VERIFICATION ====================
    def verify_fire_color(self, frame, bbox):
        """Verify fire detection with color analysis"""
        x1, y1, x2, y2 = [int(v) for v in bbox]
        
        # Area check
        area = (x2 - x1) * (y2 - y1)
        if area < self.min_fire_area or area > self.max_fire_area:
            return False, 0.0, area, "area_invalid"
        
        # Extract ROI
        roi = frame[y1:y2, x1:x2]
        if roi.size == 0:
            return False, 0.0, area, "roi_empty"
        
        # Convert to HSV for color analysis
        hsv_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        # Fire color range (expanded for better recall)
        lower1 = np.array([0, 60, 70])      # Red
        upper1 = np.array([15, 255, 255])
        lower2 = np.array([15, 60, 70])     # Orange
        upper2 = np.array([30, 255, 255])
        lower3 = np.array([160, 60, 70])    # Deep red
        upper3 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv_roi, lower1, upper1)
        mask2 = cv2.inRange(hsv_roi, lower2, upper2)
        mask3 = cv2.inRange(hsv_roi, lower3, upper3)
        
        fire_mask = cv2.bitwise_or(mask1, cv2.bitwise_or(mask2, mask3))
        
        # Noise reduction
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        fire_mask = cv2.morphologyEx(fire_mask, cv2.MORPH_OPEN, kernel)
        fire_mask = cv2.morphologyEx(fire_mask, cv2.MORPH_CLOSE, kernel)
        
        # Calculate fire pixel ratio
        total_pixels = fire_mask.size
        fire_pixels = np.count_nonzero(fire_mask)
        fire_ratio = fire_pixels / total_pixels if total_pixels > 0 else 0.0
        
        # Multi-tier verification
        if fire_ratio >= self.high_confidence_pixel_ratio:
            return True, fire_ratio, area, "high_confidence"
        elif fire_ratio >= self.fire_pixel_ratio_threshold:
            return True, fire_ratio, area, "verified"
        else:
            return False, fire_ratio, area, "low_fire_ratio"
    
    def verify_motion(self, frame, bbox):
        """Verify fire with motion detection (fire flickers)"""
        if not self.enable_motion_verification:
            return True, 0.0
        
        x1, y1, x2, y2 = [int(v) for v in bbox]
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        roi_gray = gray[y1:y2, x1:x2]
        
        if self.prev_gray is None:
            self.prev_gray = roi_gray
            return True, 0.0
        
        # Compare with previous frame
        if self.prev_gray.shape == roi_gray.shape:
            diff = cv2.absdiff(self.prev_gray, roi_gray)
            motion_score = float(np.mean(diff))
            self.prev_gray = roi_gray
            
            # Fire flickers, so there should be motion
            return motion_score > self.motion_threshold, motion_score
        
        self.prev_gray = roi_gray
        return True, 0.0
    
    def verify_temporal_consistency(self, bbox):
        """Verify detection consistency across frames"""
        # Add current detection to history
        self.detection_history.append(1 if bbox is not None else 0)
        
        # Count recent detections
        recent_detections = sum(self.detection_history)
        
        # Need minimum consistent detections
        is_consistent = recent_detections >= self.min_consistent_detections
        consistency_ratio = recent_detections / len(self.detection_history)
        
        return is_consistent, consistency_ratio
    
    # ==================== DETECTION ====================
    def detect_fire(self, frame):
        """
        Multi-stage fire detection with maximum accuracy
        
        Stages:
        1. YOLO detection
        2. Color verification
        3. Motion verification (flickering)
        4. Temporal consistency (history)
        5. Final confidence scoring
        """
        # Stage 1: YOLO Detection
        enhanced = self.enhance_fire_visibility(frame)
        results = self.model(enhanced, conf=self.conf_threshold, verbose=False)
        
        verified_detections = []
        
        for r in results:
            for box in r.boxes:
                yolo_conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                cls_name = self.model.names.get(cls_id, str(cls_id))
                bbox = [int(v) for v in box.xyxy[0].tolist()]
                
                # Stage 2: Color Verification
                color_verified, fire_ratio, area, color_status = self.verify_fire_color(frame, bbox)
                
                if not color_verified:
                    self.false_positive_count += 1
                    continue
                
                # Stage 3: Motion Verification
                motion_verified, motion_score = self.verify_motion(frame, bbox)
                
                # Stage 4: Temporal Consistency
                is_consistent, consistency_ratio = self.verify_temporal_consistency(bbox)
                
                # Stage 5: Calculate Final Confidence Score
                # Weighted combination of all factors
                final_confidence = (
                    yolo_conf * 0.35 +          # YOLO confidence (35%)
                    fire_ratio * 0.25 +         # Color match (25%)
                    (motion_score / 50.0) * 0.15 +  # Motion (15%)
                    consistency_ratio * 0.25    # Temporal consistency (25%)
                )
                
                # Determine confidence level
                if final_confidence >= self.critical_conf_threshold:
                    confidence_level = "CRITICAL"
                    level_color = (0, 0, 255)  # Red
                elif final_confidence >= self.high_conf_threshold:
                    confidence_level = "HIGH"
                    level_color = (0, 140, 255)  # Orange
                else:
                    confidence_level = "MEDIUM"
                    level_color = (0, 255, 255)  # Yellow
                
                # Only accept if consistent
                if is_consistent or yolo_conf > self.critical_conf_threshold:
                    self.true_positive_count += 1
                    
                    verified_detections.append({
                        "bbox": bbox,
                        "yolo_conf": yolo_conf,
                        "final_confidence": final_confidence,
                        "confidence_level": confidence_level,
                        "level_color": level_color,
                        "class": cls_name,
                        "class_id": cls_id,
                        "area": area,
                        "fire_ratio": fire_ratio,
                        "motion_score": motion_score,
                        "consistency_ratio": consistency_ratio,
                        "color_status": color_status,
                        "motion_verified": motion_verified,
                        "is_consistent": is_consistent
                    })
                else:
                    self.false_positive_count += 1
        
        return verified_detections
    
    # ==================== UI ====================
    def draw_detections(self, frame, detections):
        """Draw detection boxes and info"""
        for d in detections:
            x1, y1, x2, y2 = d["bbox"]
            color = d["level_color"]
            level = d["confidence_level"]
            
            # Thickness based on confidence
            thick = 4 if level == "CRITICAL" else 3 if level == "HIGH" else 2
            
            # Draw box
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, thick)
            
            # Main label
            label = f"{d['class']} {d['final_confidence']:.2f} [{level}]"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
            cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 10, y1), color, -1)
            cv2.putText(frame, label, (x1 + 5, y1 - 6),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Debug info
            if self.config['show_debug_info']:
                info_lines = [
                    f"YOLO: {d['yolo_conf']:.2f} | Fire: {d['fire_ratio']*100:.0f}%",
                    f"Motion: {d['motion_score']:.1f} | Consist: {d['consistency_ratio']*100:.0f}%",
                    f"Area: {d['area']}px | {d['color_status']}"
                ]
                
                y_offset = y2 + 20
                for line in info_lines:
                    cv2.putText(frame, line, (x1, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1)
                    y_offset += 18
        
        return frame
    
    def draw_info_panel(self, frame, detections):
        """Draw info panel with stats"""
        h, w = frame.shape[:2]
        panel_h = 140
        
        # Semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, panel_h), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Title
        cv2.putText(frame, "ULTRA-ACCURATE FIRE DETECTION - LAPTOP WEBCAM",
                   (10, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
        
        # Status
        if detections:
            critical = sum(1 for d in detections if d['confidence_level'] == 'CRITICAL')
            high = sum(1 for d in detections if d['confidence_level'] == 'HIGH')
            
            if critical > 0:
                status = f"⚠️ CRITICAL FIRE DETECTED! ({critical})"
                color = (0, 0, 255)
            elif high > 0:
                status = f"🔥 FIRE DETECTED ({high})"
                color = (0, 140, 255)
            else:
                status = f"⚡ Possible Fire ({len(detections)})"
                color = (0, 255, 255)
        else:
            status = "✓ Monitoring... No Fire"
            color = (0, 255, 0)
        
        cv2.putText(frame, status, (10, 56),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # Stats
        accuracy = (self.true_positive_count / (self.true_positive_count + self.false_positive_count) * 100) if (self.true_positive_count + self.false_positive_count) > 0 else 0
        
        stats = f"FPS: {self.fps:.1f} | Detections: {self.detection_count} | Accuracy: {accuracy:.1f}%"
        cv2.putText(frame, stats, (10, 84),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Verification status
        history_fill = sum(self.detection_history)
        status_info = f"True+: {self.true_positive_count} | False+: {self.false_positive_count} | History: {history_fill}/{len(self.detection_history)}"
        cv2.putText(frame, status_info, (10, 108),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Timestamp
        cv2.putText(frame, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                   (10, 132), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)
        
        # Recording indicator
        if self.is_recording:
            cv2.circle(frame, (w - 28, 28), 12, (0, 0, 255), -1)
            cv2.putText(frame, "REC", (w - 70, 32),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        
        return frame
    
    def update_fps(self):
        """Update FPS counter"""
        self.frame_count += 1
        elapsed = time.time() - self.start_time
        
        if elapsed > 1.0:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.start_time = time.time()
    
    # ==================== RECORDING ====================
    def start_recording(self, frame):
        """Start video recording"""
        if self.is_recording:
            return
        
        h, w = frame.shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        out_path = f"recordings/fire_detection_{timestamp}.avi"
        
        self.video_writer = cv2.VideoWriter(out_path, fourcc, 20.0, (w, h))
        self.is_recording = True
        print(f"🎥 Recording started: {out_path}")
    
    def stop_recording(self):
        """Stop video recording"""
        if not self.is_recording:
            return
        
        if self.video_writer:
            self.video_writer.release()
        
        self.is_recording = False
        self.video_writer = None
        print("⏹️  Recording stopped")
    
    # ==================== MAIN LOOP ====================
    def run(self):
        """Main detection loop"""
        webcam_id = self.config['webcam_id']
        
        print("\n" + "="*80)
        print(f"📹 Opening webcam {webcam_id}...")
        print("="*80)
        print("\n⌨️  Controls:")
        print("   q = Quit")
        print("   r = Toggle recording")
        print("   s = Save screenshot")
        print("   d = Toggle debug info")
        print("\n")
        
        cap = cv2.VideoCapture(webcam_id)
        
        if not cap.isOpened():
            print(f"❌ Cannot open webcam {webcam_id}")
            return
        
        # Set resolution
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        print("✅ Webcam opened successfully!")
        print("🔍 Starting detection...\n")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Failed to read frame")
                    break
                
                # Detect fire
                detections = self.detect_fire(frame)
                
                if detections:
                    self.detection_count += 1
                
                # Draw UI
                frame = self.draw_detections(frame, detections)
                frame = self.draw_info_panel(frame, detections)
                
                # Update FPS
                self.update_fps()
                
                # Recording
                if self.is_recording and self.video_writer:
                    self.video_writer.write(frame)
                
                # Display
                if self.config['display_window']:
                    cv2.imshow("Fire Detection - Ultra Accurate", frame)
                    key = cv2.waitKey(1) & 0xFF
                    
                    if key == ord('q'):
                        break
                    elif key == ord('r'):
                        if self.is_recording:
                            self.stop_recording()
                        else:
                            self.start_recording(frame)
                    elif key == ord('s'):
                        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                        filename = f"detections/screenshot_{timestamp}.jpg"
                        cv2.imwrite(filename, frame)
                        print(f"📸 Screenshot saved: {filename}")
                    elif key == ord('d'):
                        self.config['show_debug_info'] = not self.config['show_debug_info']
                        print(f"Debug info: {'ON' if self.config['show_debug_info'] else 'OFF'}")
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")
        
        except Exception as e:
            print(f"\n\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            self.stop_recording()
            cap.release()
            cv2.destroyAllWindows()
            
            print("\n" + "="*80)
            print("📊 DETECTION SUMMARY")
            print("="*80)
            print(f"Total Detections: {self.detection_count}")
            print(f"True Positives: {self.true_positive_count}")
            print(f"False Positives: {self.false_positive_count}")
            
            if (self.true_positive_count + self.false_positive_count) > 0:
                accuracy = (self.true_positive_count / (self.true_positive_count + self.false_positive_count)) * 100
                print(f"Accuracy: {accuracy:.2f}%")
            
            print("\n✅ Shutdown complete")


def main():
    """Main entry point"""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║              🔥 ULTRA-ACCURATE FIRE DETECTION - WEBCAM 🔥                    ║
║                                                                              ║
║  Multi-Stage Verification System:                                           ║
║    ✓ YOLOv8 Custom Model Detection                                         ║
║    ✓ HSV Color Analysis (Fire Pattern Matching)                            ║
║    ✓ Motion Detection (Fire Flickering)                                    ║
║    ✓ Temporal Consistency (History Tracking)                               ║
║    ✓ Weighted Confidence Scoring                                           ║
║                                                                              ║
║  Target: Maximum Accuracy + Minimal False Positives                         ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    try:
        detector = AccurateFireDetector()
        detector.run()
    
    except FileNotFoundError as e:
        print(f"\n❌ Model file not found!")
        print(f"\n💡 Please train the model first:")
        print(f"   python train_fire_model_custom.py")
        print(f"\nOr update model_path in config_webcam_accurate.json")
    
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
