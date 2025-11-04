"""
ESP32-CAM Fire Detection Web Dashboard
=======================================
Modern web interface untuk monitoring fire detection system
Features:
- Live ESP32-CAM stream
- Detection gallery with filtering
- Real-time statistics
- Log viewer
- Responsive design

Author: AI Assistant
Date: 2025
"""

from flask import Flask, render_template, jsonify, Response, send_from_directory
from flask_cors import CORS
import os
import json
import glob
from datetime import datetime, timedelta
from pathlib import Path
import requests
from collections import defaultdict
import cv2
import numpy as np

app = Flask(__name__)
CORS(app)

# Load config
CONFIG_PATH = "config_yolov10.json"
with open(CONFIG_PATH, 'r') as f:
    CONFIG = json.load(f)

# Paths
DETECTIONS_DIR = "detections"
LOGS_DIR = CONFIG.get("log_dir", "logs")
ESP32_CAM_URL = CONFIG.get("esp32_cam_url", "")


# ==================== ROUTES ====================

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/config')
def get_config():
    """Get system configuration"""
    return jsonify({
        'esp32_cam_url': CONFIG.get('esp32_cam_url'),
        'model_path': CONFIG.get('model_path'),
        'conf_threshold': CONFIG.get('conf_threshold'),
        'high_conf_threshold': CONFIG.get('high_conf_threshold'),
        'enable_fire_enhancement': CONFIG.get('enable_fire_enhancement'),
        'mqtt_enabled': 'mqtt' in CONFIG
    })


@app.route('/api/stats')
def get_stats():
    """Get detection statistics"""
    try:
        # Count detection images
        detection_files = glob.glob(os.path.join(DETECTIONS_DIR, "fire_*.jpg"))
        total_detections = len(detection_files)
        
        # Group by date
        detections_by_date = defaultdict(int)
        for file in detection_files:
            filename = os.path.basename(file)
            # Extract date from filename: fire_20251027_080427.jpg
            parts = filename.split('_')
            if len(parts) >= 2:
                date_str = parts[1] if parts[1].isdigit() else parts[2]
                if len(date_str) == 8:  # YYYYMMDD
                    date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}"
                    detections_by_date[date] += 1
        
        # Recent detections (last 24 hours)
        recent_count = 0
        now = datetime.now()
        yesterday = now - timedelta(days=1)
        
        for file in detection_files:
            mtime = os.path.getmtime(file)
            file_time = datetime.fromtimestamp(mtime)
            if file_time > yesterday:
                recent_count += 1
        
        # Parse latest log file
        log_files = glob.glob(os.path.join(LOGS_DIR, "*.log"))
        latest_detection_time = None
        
        if log_files:
            latest_log = max(log_files, key=os.path.getmtime)
            log_name = os.path.basename(latest_log)
            # Extract date from log filename
            log_date = log_name.split('_')[-1].replace('.log', '')
            latest_detection_time = log_date
        
        return jsonify({
            'total_detections': total_detections,
            'recent_detections_24h': recent_count,
            'detections_by_date': dict(detections_by_date),
            'latest_detection': latest_detection_time,
            'system_status': 'active' if recent_count > 0 else 'idle'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/detections')
def get_detections():
    """Get list of detection images"""
    try:
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        date_filter = request.args.get('date', None)
        
        # Get all detection images
        pattern = os.path.join(DETECTIONS_DIR, "fire_*.jpg")
        files = glob.glob(pattern)
        
        # Filter by date if specified
        if date_filter:
            date_str = date_filter.replace('-', '')  # 2025-10-27 -> 20251027
            files = [f for f in files if date_str in os.path.basename(f)]
        
        # Sort by modification time (newest first)
        files.sort(key=os.path.getmtime, reverse=True)
        
        # Paginate
        total = len(files)
        files = files[offset:offset + limit]
        
        # Build response
        detections = []
        for file in files:
            filename = os.path.basename(file)
            stat = os.stat(file)
            
            # Extract timestamp from filename
            parts = filename.replace('.jpg', '').split('_')
            timestamp_str = None
            if len(parts) >= 3:
                date_part = parts[-2]
                time_part = parts[-1]
                if len(date_part) == 8 and len(time_part) == 6:
                    timestamp_str = f"{date_part[:4]}-{date_part[4:6]}-{date_part[6:]} {time_part[:2]}:{time_part[2:4]}:{time_part[4:]}"
            
            detections.append({
                'filename': filename,
                'path': f'/detections/{filename}',
                'size': stat.st_size,
                'timestamp': timestamp_str or datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                'mtime': stat.st_mtime
            })
        
        return jsonify({
            'detections': detections,
            'total': total,
            'offset': offset,
            'limit': limit
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/detections/<filename>')
def serve_detection_image(filename):
    """Serve detection image"""
    return send_from_directory(DETECTIONS_DIR, filename)


@app.route('/api/logs')
def get_logs():
    """Get recent log entries"""
    try:
        log_files = glob.glob(os.path.join(LOGS_DIR, "*.log"))
        
        if not log_files:
            return jsonify({'logs': [], 'total': 0})
        
        # Get the most recent log file
        latest_log = max(log_files, key=os.path.getmtime)
        
        # Read last N lines
        limit = int(request.args.get('limit', 100))
        
        try:
            with open(latest_log, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            # Take last N lines
            recent_lines = lines[-limit:] if len(lines) > limit else lines
            
            return jsonify({
                'logs': recent_lines,
                'total': len(lines),
                'log_file': os.path.basename(latest_log)
            })
        
        except Exception as read_error:
            return jsonify({
                'logs': [],
                'total': 0,
                'error': f'Could not read log: {str(read_error)}'
            })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/stream')
def video_stream():
    """Proxy ESP32-CAM video stream"""
    try:
        # Try to get stream from ESP32-CAM
        stream = requests.get(ESP32_CAM_URL, stream=True, timeout=5)
        
        def generate():
            for chunk in stream.iter_content(chunk_size=1024):
                yield chunk
        
        return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')
    
    except Exception as e:
        # Return error image if stream not available
        def generate_error():
            # Create error image
            img = np.zeros((480, 640, 3), dtype=np.uint8)
            text = "ESP32-CAM Not Available"
            cv2.putText(img, text, (120, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            ret, buffer = cv2.imencode('.jpg', img)
            frame = buffer.tobytes()
            
            while True:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        
        return Response(generate_error(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/api/system_info')
def get_system_info():
    """Get system information"""
    try:
        # Check if ESP32-CAM is reachable
        esp32_status = 'offline'
        try:
            r = requests.get(ESP32_CAM_URL, timeout=2)
            if r.status_code == 200:
                esp32_status = 'online'
        except:
            pass
        
        # Get disk usage
        import shutil
        total, used, free = shutil.disk_usage(os.getcwd())
        
        return jsonify({
            'esp32_status': esp32_status,
            'esp32_url': ESP32_CAM_URL,
            'disk_usage': {
                'total_gb': round(total / (1024**3), 2),
                'used_gb': round(used / (1024**3), 2),
                'free_gb': round(free / (1024**3), 2),
                'percent': round((used / total) * 100, 1)
            },
            'detections_count': len(glob.glob(os.path.join(DETECTIONS_DIR, "*.jpg"))),
            'logs_count': len(glob.glob(os.path.join(LOGS_DIR, "*.log")))
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== MAIN ====================

if __name__ == '__main__':
    # Create directories if they don't exist
    Path(DETECTIONS_DIR).mkdir(exist_ok=True)
    Path(LOGS_DIR).mkdir(exist_ok=True)
    Path('templates').mkdir(exist_ok=True)
    Path('static').mkdir(exist_ok=True)
    
    print("\n" + "="*70)
    print("🌐 ESP32-CAM FIRE DETECTION WEB DASHBOARD")
    print("="*70)
    print(f"📍 Dashboard URL: http://localhost:5000")
    print(f"📹 ESP32-CAM URL: {ESP32_CAM_URL}")
    print(f"📁 Detections: {DETECTIONS_DIR}")
    print(f"📝 Logs: {LOGS_DIR}")
    print("="*70)
    print("\n🚀 Starting web server...\n")
    
    # Import here to avoid circular import
    from flask import request
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
