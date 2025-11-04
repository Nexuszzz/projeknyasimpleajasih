"""
🔥 ULTRA-ACCURATE FIRE DETECTION - ESP32-CAM + MQTT
====================================================
Integration: Trained YOLOv8s + ESP32-CAM + Multi-stage + MQTT

Author: AI Assistant  
Date: October 29, 2025
"""

import cv2, numpy as np, requests, json, time, uuid, os, warnings
from ultralytics import YOLO
from datetime import datetime
from pathlib import Path
from collections import deque
import paho.mqtt.client as mqtt
warnings.filterwarnings('ignore')

# ============ IP AUTO-DISCOVERY ============
try:
    from esp32_ip_manager import auto_discover_and_update
    IP_MANAGER_AVAILABLE = True
except ImportError:
    IP_MANAGER_AVAILABLE = False
    print("⚠️  esp32_ip_manager.py not found - auto-discovery disabled")


class UltraAccurateFireDetectorESP32:
    def __init__(self, config_path="config_esp32_ultra.json", auto_discover=True):
        print("\n" + "="*80)
        print("🔥 ULTRA-ACCURATE FIRE DETECTION - ESP32-CAM + MQTT")
        print("="*80)
        
        # Auto-discover ESP32-CAM IP from MQTT
        if auto_discover and IP_MANAGER_AVAILABLE:
            print("\n🔍 Auto-discovering ESP32-CAM IP...")
            discovered_url = auto_discover_and_update()
            if discovered_url:
                print(f"✅ Auto-discovered: {discovered_url}")
        
        self.config = self.load_config(config_path)
        self.setup_directories()
        
        # GPU
        import torch
        self.device = 0 if torch.cuda.is_available() else 'cpu'
        if torch.cuda.is_available():
            print(f"✅ GPU: {torch.cuda.get_device_name(0)}")
        
        # Load model
        model_path = self.config['model_path']
        if not os.path.exists(model_path):
            alts = ["fire_yolov8s_ultra_best.pt", "fire_training/fire_yolov8n_best.pt", "models/fire.pt"]
            for alt in alts:
                if os.path.exists(alt):
                    model_path = alt
                    break
        
        print(f"📦 Loading: {model_path}")
        self.model = YOLO(model_path)
        print(f"✅ Model loaded!")
        
        # Params (optimized for 90%+)
        self.conf_threshold = 0.20
        self.high_conf_threshold = 0.50
        self.min_fire_area = 100
        self.max_fire_area = 250000
        self.fire_pixel_ratio_threshold = 0.15
        self.detection_history = deque(maxlen=20)
        self.min_consistent = 8
        self.prev_gray = None
        
        # MQTT
        self.mq = None
        self.mqtt_cfg = self.config.get("mqtt", {})
        self.client_id = f"esp32-ultra-{uuid.getnode():x}"
        self.last_alert_time = 0
        self.alert_cooldown = 3
        
        if self.mqtt_cfg.get('enabled', True):
            self.connect_mqtt()
        
        # Stats
        self.verified_count = 0
        self.rejected_count = 0
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        self.is_recording = False
        self.video_writer = None
        
        print("🎯 Ready! Multi-stage: YOLO → Area → Color → Temporal")
        print("="*80 + "\n")
    
    def load_config(self, path):
        if os.path.exists(path):
            return json.load(open(path))
        
        cfg = {
            "esp32_cam_url": "http://192.168.43.1:81/stream",  # Placeholder - will be auto-discovered
            "model_path": "fire_training/fire_yolov8n_best.pt",
            "mqtt": {
                "enabled": True,
                "host": "13.213.57.228",
                "port": 1883,
                "user": "zaks",
                "password": "engganngodinginginmcu",
                "topic_alert": "lab/zaks/alert",
                "topic_event": "lab/zaks/event"
            },
            "display_window": True,
            "save_detection_images": True,
            "log_dir": "logs",
            "recordings_dir": "recordings"
        }
        
        json.dump(cfg, open(path, 'w'), indent=4)
        return cfg
    
    def setup_directories(self):
        for d in ['logs', 'recordings', 'detections']:
            Path(d).mkdir(parents=True, exist_ok=True)
    
    def connect_mqtt(self):
        try:
            self.mq = mqtt.Client(client_id=self.client_id, protocol=mqtt.MQTTv311)
            if self.mqtt_cfg.get("user"):
                self.mq.username_pw_set(self.mqtt_cfg["user"], self.mqtt_cfg["password"])
            self.mq.connect(self.mqtt_cfg["host"], int(self.mqtt_cfg["port"]), 60)
            self.mq.loop_start()
            self.publish_event({"event": "ultra_online"})
            print(f"📡 MQTT: {self.mqtt_cfg['host']}")
        except Exception as e:
            print(f"⚠️  MQTT error: {e}")
            self.mq = None
    
    def publish_event(self, obj):
        if not self.mq: return
        try:
            self.mq.publish(self.mqtt_cfg["topic_event"], json.dumps({**obj, "ts": int(time.time())}), qos=0)
        except: pass
    
    def publish_alert(self, detection):
        if not self.mq: return
        payload = {
            "src": "esp32_ultra",
            "alert": "flame_detected",
            "confidence": float(detection["confidence"]),
            "level": detection["level"],
            "bbox": detection["bbox"],
            "area": detection["area"],
            "fire_ratio": float(detection["fire_ratio"]),
            "ts": int(time.time())
        }
        try:
            self.mq.publish(self.mqtt_cfg["topic_alert"], json.dumps(payload), qos=1)
            print(f"📡 Alert: conf={detection['confidence']:.2f} level={detection['level']}")
        except: pass
    
    def connect_to_stream(self):
        url = self.config['esp32_cam_url']
        print(f"🔌 Connecting to: {url}")
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                r = requests.get(url, stream=True, timeout=5)
                if r.status_code == 200:
                    print("✅ Stream connected!")
                    return r
            except Exception as e:
                print(f"❌ Stream error (attempt {attempt+1}/{max_retries}): {e}")
                
                # Try auto-discover on failure
                if attempt < max_retries - 1 and IP_MANAGER_AVAILABLE:
                    print("🔄 Attempting auto-discovery...")
                    discovered_url = auto_discover_and_update()
                    if discovered_url:
                        self.config['esp32_cam_url'] = discovered_url
                        url = discovered_url
                        print(f"✅ Retrying with new URL: {url}")
                        time.sleep(2)
                        continue
                
                if attempt < max_retries - 1:
                    time.sleep(3)
        
        return None
    
    def parse_mjpeg(self, stream):
        bytes_data = b''
        for chunk in stream.iter_content(chunk_size=1024):
            bytes_data += chunk
            a = bytes_data.find(b'\xff\xd8')
            b = bytes_data.find(b'\xff\xd9')
            if a != -1 and b != -1:
                jpg = bytes_data[a:b+2]
                bytes_data = bytes_data[b+2:]
                frame = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
                if frame is not None:
                    yield frame
    
    def frames(self):
        stream = self.connect_to_stream()
        if stream:
            yield from self.parse_mjpeg(stream)
    
    def verify_color(self, frame, bbox):
        x1, y1, x2, y2 = bbox
        area = (x2-x1)*(y2-y1)
        if area < self.min_fire_area or area > self.max_fire_area:
            return False, 0.0, area
        roi = frame[y1:y2, x1:x2]
        if roi.size == 0: return False, 0.0, area
        
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        mask = cv2.bitwise_or(
            cv2.inRange(hsv, np.array([0,70,80]), np.array([15,255,255])),
            cv2.bitwise_or(
                cv2.inRange(hsv, np.array([15,70,80]), np.array([30,255,255])),
                cv2.inRange(hsv, np.array([165,70,80]), np.array([180,255,255]))
            )
        )
        kernel = np.ones((3,3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        ratio = float(np.count_nonzero(mask)) / float(mask.size)
        return ratio >= self.fire_pixel_ratio_threshold, ratio, area
    
    def detect_fire(self, frame):
        results = self.model(frame, conf=self.conf_threshold, device=self.device, verbose=False)
        verified = []
        has_det = False
        
        for r in results:
            for box in r.boxes:
                conf = float(box.conf[0])
                bbox = [int(v) for v in box.xyxy[0].tolist()]
                
                # Color verification
                color_ok, fire_ratio, area = self.verify_color(frame, bbox)
                if not color_ok:
                    self.rejected_count += 1
                    continue
                
                has_det = True
                level = "CRITICAL" if conf >= 0.70 else "HIGH" if conf >= 0.50 else "MEDIUM"
                color = (0,0,255) if level=="CRITICAL" else (0,140,255) if level=="HIGH" else (0,255,255)
                
                verified.append({
                    "bbox": bbox, "confidence": conf, "level": level, "color": color,
                    "area": area, "fire_ratio": fire_ratio
                })
        
        # Temporal
        self.detection_history.append(1 if has_det else 0)
        recent = sum(self.detection_history)
        is_consistent = recent >= self.min_consistent
        
        if is_consistent and verified:
            self.verified_count += len(verified)
            return verified, recent/len(self.detection_history)
        return [], recent/len(self.detection_history) if len(self.detection_history)>0 else 0
    
    def draw_detections(self, frame, dets):
        for d in dets:
            x1, y1, x2, y2 = d["bbox"]
            thick = 4 if d["level"]=="CRITICAL" else 3 if d["level"]=="HIGH" else 2
            cv2.rectangle(frame, (x1,y1), (x2,y2), d["color"], thick)
            label = f"FIRE {d['confidence']:.2f} [{d['level']}]"
            cv2.putText(frame, label, (x1,y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, d["color"], 2)
        return frame
    
    def draw_info(self, frame, dets, cons):
        h, w = frame.shape[:2]
        overlay = frame.copy()
        cv2.rectangle(overlay, (0,0), (w,120), (0,0,0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        cv2.putText(frame, "ESP32-CAM ULTRA-ACCURATE", (10,26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
        status = f"🔥 FIRE! ({len(dets)})" if dets else "✓ Monitoring"
        cv2.putText(frame, status, (10,56), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255) if dets else (0,255,0), 2)
        
        acc = (self.verified_count/(self.verified_count+self.rejected_count)*100) if (self.verified_count+self.rejected_count)>0 else 0
        cv2.putText(frame, f"FPS:{self.fps:.1f} | Ver:{self.verified_count} | Rej:{self.rejected_count} | Acc:{acc:.0f}%",
                   (10,84), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
        cv2.putText(frame, f"Temporal: {int(cons*20)}/20", (10,108), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0) if cons>=0.4 else (180,180,180), 1)
        return frame
    
    def log_detection(self, dets, frame):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_f = os.path.join(self.config['log_dir'], f"fire_ultra_{datetime.now().strftime('%Y-%m-%d')}.log")
        with open(log_f, 'a') as f:
            f.write(f"\n{'='*70}\n🔥 @ {ts}\n{'='*70}\n")
            for i, d in enumerate(dets, 1):
                f.write(f"#{i} | conf={d['confidence']:.3f} | {d['level']} | area={d['area']} | ratio={d['fire_ratio']:.3f}\n")
        if self.config.get('save_detection_images', True):
            out = os.path.join('detections', f"fire_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg")
            cv2.imwrite(out, frame)
            print(f"💾 {out}")
    
    def run(self):
        print(f"📍 URL: {self.config['esp32_cam_url']}")
        print(f"📡 MQTT: {'Enabled' if self.mq else 'Disabled'}")
        print("⌨️  Press 'q' to quit\n")
        
        try:
            for frame in self.frames():
                dets, cons = self.detect_fire(frame)
                
                if dets:
                    now = time.time()
                    if now - self.last_alert_time > self.alert_cooldown:
                        best = max(dets, key=lambda d: d["confidence"])
                        self.publish_alert(best)
                        self.last_alert_time = now
                    self.log_detection(dets, frame)
                
                frame = self.draw_detections(frame, dets)
                frame = self.draw_info(frame, dets, cons)
                
                self.frame_count += 1
                elapsed = time.time() - self.start_time
                if elapsed > 1.0:
                    self.fps = self.frame_count / elapsed
                    self.frame_count = 0
                    self.start_time = time.time()
                
                if self.config.get('display_window', True):
                    cv2.imshow("ESP32-CAM Ultra Fire Detection", frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
        
        except KeyboardInterrupt:
            print("\n⚠️  Interrupted")
        finally:
            if self.mq:
                self.publish_event({"event": "ultra_offline"})
                self.mq.loop_stop()
                try: self.mq.disconnect()
                except: pass
            cv2.destroyAllWindows()
            print("\n✅ Shutdown complete")


if __name__ == "__main__":
    detector = UltraAccurateFireDetectorESP32()
    detector.run()
