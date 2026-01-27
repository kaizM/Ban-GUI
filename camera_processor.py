import cv2
import threading
import time
import config
import numpy as np


class CameraProcessor:
    """
    Handles connecting to an RTSP camera, grabbing frames, and sending frames
    to a callback function for processing.
    Ensures privacy masks are applied before any processing or display.
    """

    def __init__(self, camera_config: dict, frame_callback, db=None):
        self.camera_id = camera_config["id"]
        self.camera_name = camera_config["name"]
        self.rtsp_url = camera_config["rtsp_url"]
        self.enabled = camera_config.get("enabled", True)
        self.frame_callback = frame_callback
        self.db = db
        self.running = False
        self.thread = None
        self.cap = None
        self.frame_count = 0
        self.masks = config.PRIVACY_MASKS.get(self.camera_id, [])

    def start(self):
        """Start camera in a background thread."""
        if not self.enabled:
            return

        if not self.thread:
            self.running = True
            self.thread = threading.Thread(target=self._run_stream, daemon=True)
            self.thread.start()
            if self.db:
                self.db.log_audit("SYSTEM", "CAMERA_START", f"Started camera {self.camera_name} (ID: {self.camera_id})")

    def stop(self):
        """Stop camera processing."""
        self.running = False
        if self.cap:
            self.cap.release()
        if self.db:
            self.db.log_audit("SYSTEM", "CAMERA_STOP", f"Stopped camera {self.camera_name} (ID: {self.camera_id})")

    def _apply_mask(self, frame):
        """Applies privacy masks to the frame (Section 054)."""
        if not self.masks:
            return frame

        h, w = frame.shape[:2]
        mask = np.ones((h, w), dtype=np.uint8) * 255

        for poly in self.masks:
            # Convert normalized to pixel coordinates
            pts = np.array([(int(p[0] * w), int(p[1] * h)) for p in poly], np.int32)
            cv2.fillPoly(mask, [pts], 0)

        # Apply mask to frame (black out sensitive areas)
        return cv2.bitwise_and(frame, frame, mask=mask)

    def _run_stream(self):
        """Connect and maintain RTSP stream."""
        while self.running:
            try:
                self.cap = cv2.VideoCapture(self.rtsp_url)

                if not self.cap.isOpened():
                    if self.db:
                        self.db.log_audit("SYSTEM", "CAMERA_OFFLINE", f"Failed to connect to {self.camera_name}")
                    time.sleep(config.RECONNECT_DELAY)
                    continue

                if self.db:
                    self.db.log_audit("SYSTEM", "CAMERA_ONLINE", f"Connected to {self.camera_name}")

                while self.running:
                    ret, frame = self.cap.read()
                    if not ret:
                        break

                    self.frame_count += 1
                    if self.frame_count % config.FRAME_SKIP != 0:
                        continue

                    # Resize for performance (Section 004/039)
                    frame = cv2.resize(frame, (config.DISPLAY_WIDTH, config.DISPLAY_HEIGHT))

                    # APPLY PRIVACY MASK (Section 054) - MUST BE DONE BEFORE CALLBACK
                    frame = self._apply_mask(frame)

                    # Send frame to callback for event detection and display
                    if self.frame_callback:
                        self.frame_callback(self.camera_id, frame)

                self.cap.release()
                time.sleep(config.RECONNECT_DELAY)

            except Exception as e:
                time.sleep(config.RECONNECT_DELAY)
                continue
