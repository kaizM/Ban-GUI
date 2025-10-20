from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import threading
import time
from datetime import datetime
from database import SurveillanceDB
from plate_detector import PlateDetector
from face_detector import FaceDetector
from camera_processor import CameraProcessor
import config

app = Flask(__name__)
CORS(app)

class SurveillanceSystem:
    def __init__(self):
        self.db = SurveillanceDB(config.DATABASE_PATH)
        self.plate_detector = None
        self.face_detector = None
        self.cameras = []
        self.running = False
        self.detection_counts = {'faces': 0, 'plates': 0}
        self.last_detection_time = {}
        self.recent_detections = []
        self.lock = threading.Lock()

    def process_frame(self, camera_id, frame):
        if not self.running or not self.face_detector or not self.plate_detector:
            return
        
        current_time = time.time()
        last_time = self.last_detection_time.get(camera_id, 0)
        
        if current_time - last_time < config.DETECTION_INTERVAL_SECONDS:
            return
        
        self.last_detection_time[camera_id] = current_time
        
        # Detect faces
        face_results = self.face_detector.detect_faces(frame)
        for face in face_results:
            if face['confidence'] >= config.MIN_FACE_CONFIDENCE:
                self.db.log_detection(
                    camera_id=camera_id,
                    detection_type='face',
                    face_id=face['face_id'],
                    confidence=face['confidence']
                )
                
                with self.lock:
                    self.detection_counts['faces'] += 1
                    detection_msg = {
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'camera_id': camera_id,
                        'type': 'face',
                        'value': f"ID: {face['face_id'][:8]}",
                        'confidence': f"{face['confidence']:.2f}"
                    }
                    self.recent_detections.insert(0, detection_msg)
                    if len(self.recent_detections) > 50:
                        self.recent_detections.pop()
        
        # Detect plates
        plate_results = self.plate_detector.detect_plates(frame)
        for plate in plate_results:
            if plate['confidence'] >= config.MIN_PLATE_CONFIDENCE:
                self.db.log_detection(
                    camera_id=camera_id,
                    detection_type='plate',
                    license_plate=plate['text'],
                    confidence=plate['confidence']
                )
                
                with self.lock:
                    self.detection_counts['plates'] += 1
                    detection_msg = {
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'camera_id': camera_id,
                        'type': 'plate',
                        'value': plate['text'],
                        'confidence': f"{plate['confidence']:.2f}"
                    }
                    self.recent_detections.insert(0, detection_msg)
                    if len(self.recent_detections) > 50:
                        self.recent_detections.pop()

    def start(self):
        if self.running:
            return {'success': False, 'message': 'System already running'}
        
        try:
            self.plate_detector = PlateDetector()
            self.face_detector = FaceDetector()
            
            self.running = True
            
            for camera_config in config.CAMERA_CONFIGS:
                if camera_config['enabled']:
                    processor = CameraProcessor(camera_config, self.process_frame)
                    processor.start()
                    self.cameras.append(processor)
            
            return {'success': True, 'message': 'Surveillance system started'}
        except Exception as e:
            self.running = False
            return {'success': False, 'message': f'Error: {str(e)}'}

    def stop(self):
        if not self.running:
            return {'success': False, 'message': 'System not running'}
        
        self.running = False
        
        for camera in self.cameras:
            camera.stop()
        
        self.cameras = []
        
        return {'success': True, 'message': 'Surveillance system stopped'}

    def get_stats(self):
        db_stats = self.db.get_detection_stats()
        return {
            'running': self.running,
            'faces': db_stats['total_faces'],
            'plates': db_stats['total_plates'],
            'active_cameras': len([c for c in self.cameras if c.running]),
            'recent_detections': self.recent_detections[:20]
        }

# Global surveillance system instance
surveillance = SurveillanceSystem()

@app.route('/')
def index():
    return render_template('index.html')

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

@app.route('/api/config', methods=['GET'])
def get_config():
    cameras = [{'id': c['id'], 'name': c['name'], 'enabled': c['enabled']} 
               for c in config.CAMERA_CONFIGS]
    return jsonify({
        'cameras': cameras,
        'frame_skip': config.FRAME_SKIP,
        'detection_interval': config.DETECTION_INTERVAL_SECONDS,
        'min_face_confidence': config.MIN_FACE_CONFIDENCE,
        'min_plate_confidence': config.MIN_PLATE_CONFIDENCE
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
