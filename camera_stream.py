# camera_stream.py
import cv2
import time
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from database import SurveillanceDB
from config import OUTPUT_DIR

@dataclass
class CamInfo:
    id: int
    name: str
    url: str

class CameraStream:
    """
    Thread-friendly camera worker. No cv2.imshow here (avoids headless crash).
    Call .start() in a thread, and .stop() to end.
    """
    def __init__(self, cam: CamInfo, db: SurveillanceDB, face_detector, plate_detector):
        self.cam = cam
        self.db = db
        self.face_detector = face_detector
        self.plate_detector = plate_detector
        self._stop = False

        self.snap_dir = Path(OUTPUT_DIR) / f"cam_{self.cam.id}"
       
