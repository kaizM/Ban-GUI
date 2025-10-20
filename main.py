import cv2
import threading
import time
import os
import tkinter as tk
import config
from database import SurveillanceDB
from surveillance_gui import SurveillanceGUI
from face_detector import FaceDetector
from plate_detector import PlateDetector

class CameraStream:
    def __init__(self, cam_id, cam_name, rtsp_url, db, face_detector, plate_detector):
        self.cam_id = cam_id
        self.cam_name = cam_name
        self.rtsp_url = rtsp_url
        self.db = db
        self.face_detector = face_detector
        self.plate_detector = plate_detector
        self.stop_flag = False
        self.display_width = getattr(config, "DISPLAY_WIDTH", 640)
        self.display_height = getattr(config, "DISPLAY_HEIGHT", 360)
        self.reconnect_delay = getattr(config, "RECONNECT_DELAY", 5)
        self.thread = None

    def start(self):
        if self.thread is None:
            self.thread = threading.Thread(target=self.update, daemon=True)
            self.thread.start()

    def update(self):
        while not self.stop_flag:
            cap = cv2.VideoCapture(self.rtsp_url)
            if not cap.isOpened():
                print(f"[Camera {self.cam_id}] ❌ Unable to open stream.")
                time.sleep(self.reconnect_delay)
                continue

            print(f"[Camera {self.cam_id}] ✅ Connected to {self.cam_name}")

            while not self.stop_flag:
                ret, frame = cap.read()
                if not ret:
                    print(f"[Camera {self.cam_id}] ⚠️ Lost connection, retrying...")
                    break

                frame = cv2.resize(frame, (self.display_width, self.display_height))

                # ---- FACE DETECTION ----
                faces = self.face_detector.detect_faces(frame)
                for (x, y, w, h, name) in faces:
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    cv2.putText(frame, name, (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    self.db.log_detection(camera_id=self.cam_id,
                                          detection_type="face",
                                          face_id=name,
                                          confidence=1.0)

                # ---- LICENSE PLATE DETECTION ----
                plates = self.plate_detector.detect_plates(frame)
                for (x, y, w, h, plate_text) in plates:
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)
                    cv2.putText(frame, plate_text, (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                    self.db.log_detection(camera_id=self.cam_id,
                                          detection_type="plate",
                                          license_plate=plate_text,
                                          confidence=1.0)

                cv2.imshow(self.cam_name, frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    self.stop_flag = True
                    break

            cap.release()
            cv2.destroyWindow(self.cam_name)
            time.sleep(self.reconnect_delay)

    def stop(self):
        self.stop_flag = True
        print(f"[Camera {self.cam_id}] Stream stopped.")


def main():
    print("===========================================")
    print("🚨 Starting Surveillance System")
    print("===========================================")

    db = SurveillanceDB(config.DATABASE_PATH)
    face_detector = FaceDetector()
    plate_detector = PlateDetector()

    os.makedirs(config.OUTPUT_FOLDER, exist_ok=True)
    cam_streams = []

    for cam_id, cam in config.CAMERA_CONFIGS.items():
        print(f"[Camera {cam_id}] Loaded {cam['name']}")
        stream = CameraStream(cam_id, cam["name"], cam["url"],
                              db, face_detector, plate_detector)
        cam_streams.append(stream)

    for stream in cam_streams:
        stream.start()

    root = tk.Tk()
    app = SurveillanceGUI(root)
    try:
        root.mainloop()
    finally:
        for stream in cam_streams:
            stream.stop()
        db.close()
        cv2.destroyAllWindows()
        print("[✅] Surveillance system stopped cleanly.")


if __name__ == "__main__":
    main()
