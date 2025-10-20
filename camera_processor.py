import cv2
import threading
import time
import config


class CameraProcessor:
    """
    Handles connecting to an RTSP camera, grabbing frames, and sending frames
    to a callback function for processing (AI detection or display).
    """

    def __init__(self, camera_config: dict, frame_callback):
        self.camera_id = camera_config["id"]
        self.camera_name = camera_config["name"]
        self.rtsp_url = camera_config["rtsp_url"]
        self.enabled = camera_config.get("enabled", True)
        self.frame_callback = frame_callback  # Function to send each frame to
        self.running = False
        self.thread = None
        self.cap = None
        self.frame_count = 0

    def start(self):
        """Start camera in a background thread."""
        if not self.enabled:
            print(f"[Camera {self.camera_id}] ⚠ Disabled in config.")
            return

        if not self.thread:
            self.running = True
            self.thread = threading.Thread(target=self._run_stream, daemon=True)
            self.thread.start()
            print(f"[Camera {self.camera_id}] ▶ Starting stream thread...")

    def stop(self):
        """Stop camera processing."""
        self.running = False
        if self.cap:
            self.cap.release()
        print(f"[Camera {self.camera_id}] ⏹ Stopped.")

    def _run_stream(self):
        """Connect and maintain RTSP stream."""
        while self.running:
            try:
                print(f"[Camera {self.camera_id}] Connecting → {self.rtsp_url}")
                self.cap = cv2.VideoCapture(self.rtsp_url)

                if not self.cap.isOpened():
                    print(f"[Camera {self.camera_id}] ❌ Connection failed. Retrying...")
                    time.sleep(config.RECONNECT_DELAY)
                    continue

                print(f"[Camera {self.camera_id}] ✅ Connected.")

                while self.running:
                    ret, frame = self.cap.read()
                    if not ret:
                        print(f"[Camera {self.camera_id}] ⚠ Lost stream. Reconnecting...")
                        break

                    self.frame_count += 1

                    # Apply frame skip to reduce CPU usage
                    if self.frame_count % config.FRAME_SKIP != 0:
                        continue

                    # Resize for performance
                    frame = cv2.resize(frame, (config.DISPLAY_WIDTH, config.DISPLAY_HEIGHT))

                    # Send frame to callback
                    if self.frame_callback:
                        self.frame_callback(self.camera_id, frame)

                self.cap.release()
                time.sleep(config.RECONNECT_DELAY)

            except Exception as e:
                print(f"[Camera {self.camera_id}] ❗ ERROR: {e}")
                time.sleep(config.RECONNECT_DELAY)
                continue


def on_plate_detected(camera_id, frame_bgr, plate_bbox, plate_text_or_none, db, now_ts=None):
    """
    Gate alerts so they ONLY fire when plate matches ban list.
    """
    if camera_id not in config.OCR_ENABLED_CAMERA_IDS:
        return  # OCR only on outside cams

    if not config.ALERTS_FOR_PLATES_ONLY_ON_BAN:
        return  # safety switch

    x1, y1, x2, y2 = plate_bbox
    h, w = frame_bgr.shape[:2]
    x1 = max(0, min(w-1, x1)); x2 = max(0, min(w, x2))
    y1 = max(0, min(h-1, y1)); y2 = max(0, min(h, y2))
    crop = frame_bgr[y1:y2, x1:x2].copy() if x2 > x1 and y2 > y1 else None

    matched, mtype, mvalue = is_banned_match(config.DATABASE_PATH, plate_text_or_none, crop)
    if not matched:
        return

    os.makedirs(config.PLATES_DIR, exist_ok=True)
    shot_name = f"plate_{camera_id}_{int(time.time())}.jpg"
    shot_path = os.path.join(config.PLATES_DIR, shot_name)
    if crop is not None:
        cv2.imwrite(shot_path, crop)

    # Log event
    db.add_detection(
        camera_id=camera_id,
        event_type="plate match",
        details=f"type={mtype}; value={mvalue}; text={plate_text_or_none or ''}",
        snapshot_path=shot_path
    )

    # OPTIONAL: popup + sound if your GUI exposes them
    try:
        from surveillance_gui import show_popup, play_beep  # if you have these helpers
        show_popup(f"[ALERT] BANNED PLATE ({mtype}: {mvalue}) at camera {camera_id}")
        play_beep()
    except Exception:
        pass

