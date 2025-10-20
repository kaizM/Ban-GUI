import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import threading
from datetime import datetime
import config
from camera_processor import CameraProcessor
from face_detector import FaceDetector
from plate_detector import PlateDetector
from database import SurveillanceDB
import cv2
import os
import time

class SurveillanceGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Surveillance System")
        self.root.geometry("1400x900")
        self.root.configure(bg="black")

        # Database
        self.db = SurveillanceDB(config.DATABASE_PATH)

        # AI detectors
        self.face_detector = FaceDetector()
        self.plate_detector = PlateDetector()

        # Camera processors
        self.camera_frames = {}
        self.cameras = []
        self._load_cameras()

        # Layout GUI
        self._build_gui()

        # Autostart cameras
        self.start_cameras()

        # Refresh detection stats
        self.update_stats()

    def _load_cameras(self):
        for cam in config.CAMERAS:
            self.cameras.append(CameraProcessor(cam, self.process_frame))

    def _build_gui(self):
        # Frames area (grid)
        grid_frame = tk.Frame(self.root, bg="black")
        grid_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        rows, cols = 2, 3
        for i in range(rows):
            for j in range(cols):
                index = i * cols + j
                frame = tk.Label(grid_frame, bg="black", fg="white", text=f"Camera {index+1}")
                frame.grid(row=i, column=j, padx=5, pady=5)
                self.camera_frames[index] = frame

        # Log panel
        log_frame = tk.Frame(self.root, bg="black")
        log_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.log_box = tk.Text(log_frame, height=8, bg="black", fg="white")
        self.log_box.pack(fill=tk.X)

        # Stats
        stats_frame = tk.Frame(self.root, bg="black")
        stats_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.stats_label = tk.Label(stats_frame, text="Stats loading...", bg="black", fg="lightgreen")
        self.stats_label.pack()

        # Control buttons
        button_frame = tk.Frame(self.root, bg="black")
        button_frame.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Button(button_frame, text="Start Cameras", command=self.start_cameras).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Stop Cameras", command=self.stop_cameras).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Exit", command=self.exit_program).pack(side=tk.RIGHT)

    def start_cameras(self):
        for cam in self.cameras:
            cam.start()
            self.log(f"[{cam.camera_name}] Started ✔")

    def stop_cameras(self):
        for cam in self.cameras:
            cam.stop()
        self.log("[SYSTEM] All cameras stopped")

    def exit_program(self):
        self.stop_cameras()
        self.root.quit()

    def process_frame(self, camera_id, frame):
        """Handle each incoming frame: display + detect."""
        try:
            cam = next(c for c in config.CAMERAS if c["id"] == camera_id)
            idx = config.CAMERAS.index(cam)

            # Detect faces
            faces = self.face_detector.detect_faces(frame, camera_id)

            # Detect plates
            plates = self.plate_detector.detect_plates(frame, camera_id)

            # Draw overlays
            for f in faces:
                x1, y1, x2, y2 = f['bbox']
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
            for p in plates:
                x1, y1, x2, y2 = p['bbox']
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,255), 2)

            # Show frame in GUI
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img_pil = ImageTk.PhotoImage(image=Image.fromarray(img))
            self.camera_frames[idx].config(image=img_pil)
            self.camera_frames[idx].image = img_pil

        except Exception as e:
            self.log(f"[ERROR] Frame processing error: {e}")

    def log(self, msg):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_box.insert(tk.END, f"[{timestamp}] {msg}\n")
        self.log_box.see(tk.END)

    def update_stats(self):
        stats = self.db.get_detection_stats()
        self.stats_label.config(
            text=f"Faces: {stats['total_faces']} | Plates: {stats['total_plates']} | Events: {stats['total_events']}"
        )
        self.root.after(2000, self.update_stats)

def main():
    root = tk.Tk()
    app = SurveillanceGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()


