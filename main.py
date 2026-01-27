import cv2
import time
import os
import config
from database import SurveillanceDB
from camera_processor import CameraProcessor
from event_detector import EventDetector

def main():
    print("===========================================")
    print("🚨 Starting Privacy-First Surveillance System (Headless)")
    print("===========================================")

    db = SurveillanceDB(config.DATABASE_PATH)
    event_detector = EventDetector()

    db.log_audit("SYSTEM", "HEADLESS_START", "Surveillance system started in headless mode")

    def frame_callback(camera_id, frame):
        # Detect non-identifying events
        events = event_detector.detect_events(frame)

        for event in events:
            if event['confidence'] > 0.6:
                db.log_event(camera_id, event['type'], event['details'], event['confidence'])
                print(f"[Camera {camera_id}] {event['type'].upper()} - {event['details']}")

    processors = []
    for cam_config in config.CAMERA_CONFIGS:
        if cam_config.get("enabled", True):
            print(f"[Camera {cam_config['id']}] Loading {cam_config['name']}...")
            processor = CameraProcessor(cam_config, frame_callback, db=db)
            processor.start()
            processors.append(processor)

    try:
        while True:
            # Periodic health check and purge
            db.purge_old_data(config.RETENTION_DAYS)
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n[!] Stopping system...")
    finally:
        for p in processors:
            p.stop()
        db.log_audit("SYSTEM", "HEADLESS_STOP", "Surveillance system stopped")
        print("[✅] System stopped cleanly.")

if __name__ == "__main__":
    main()
