from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import threading
import time
from datetime import datetime
from database import SurveillanceDB
from event_detector import EventDetector
from camera_processor import CameraProcessor
import config

app = Flask(__name__)
CORS(app)

class SurveillanceSystem:
    def __init__(self):
        self.db = SurveillanceDB(config.DATABASE_PATH)
        self.event_detector = EventDetector()
        self.cameras = []
        self.running = False
        self.last_detection_time = {}
        self.recent_events = []
        self.lock = threading.Lock()

    def process_frame(self, camera_id, frame):
        if not self.running:
            return
        
        current_time = time.time()
        last_time = self.last_detection_time.get(camera_id, 0)
        
        if current_time - last_time < config.DETECTION_INTERVAL_SECONDS:
            return
        
        # Detect non-identifying events (Section 032, 033)
        events = self.event_detector.detect_events(frame)
        
        for event in events:
            if event['confidence'] > 0.6:
                self.last_detection_time[camera_id] = current_time
                self.db.log_event(camera_id, event['type'], event['details'], event['confidence'])
                
                with self.lock:
                    event_msg = {
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'camera_id': camera_id,
                        'type': event['type'],
                        'details': event['details'],
                        'confidence': f"{event['confidence']:.2f}"
                    }
                    self.recent_events.insert(0, event_msg)
                    if len(self.recent_events) > 50:
                        self.recent_events.pop()

    def start(self, user_id="API"):
        if self.running:
            return {'success': False, 'message': 'System already running'}
        
        try:
            self.running = True
            for camera_config in config.CAMERA_CONFIGS:
                if camera_config.get('enabled', True):
                    processor = CameraProcessor(camera_config, self.process_frame, db=self.db)
                    processor.start()
                    self.cameras.append(processor)
            
            self.db.log_audit(user_id, "API_START", "Surveillance system started via API")
            return {'success': True, 'message': 'Surveillance system started'}
        except Exception as e:
            self.running = False
            return {'success': False, 'message': f'Error: {str(e)}'}

    def stop(self, user_id="API"):
        if not self.running:
            return {'success': False, 'message': 'System not running'}
        
        self.running = False
        for camera in self.cameras:
            camera.stop()
        self.cameras = []
        self.db.log_audit(user_id, "API_STOP", "Surveillance system stopped via API")
        return {'success': True, 'message': 'Surveillance system stopped'}

    def get_stats(self):
        stats = self.db.get_event_stats()
        return {
            'running': self.running,
            'motion_count': stats['motion'],
            'person_count': stats['person_presence'],
            'active_cameras': len([c for c in self.cameras if c.running]),
            'recent_events': self.recent_events[:20]
        }

# Global surveillance system instance
surveillance = SurveillanceSystem()

@app.route('/')
def index():
    return "Privacy-First Surveillance API is running."

@app.route('/api/start', methods=['POST'])
def start_surveillance():
    result = surveillance.start()
    return jsonify(result)

@app.route('/api/stop', methods=['POST'])
def stop_surveillance():
    result = surveillance.stop()
    return jsonify(result)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    stats = surveillance.get_stats()
    return jsonify(stats)

@app.route('/api/audit', methods=['GET'])
def get_audit():
    # Only return if authorized (simplified here)
    logs = surveillance.db.get_audit_logs(limit=50)
    return jsonify(logs)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
