import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import threading
from datetime import datetime
import config
from camera_processor import CameraProcessor
from event_detector import EventDetector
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

        # Current user for RBAC
        self.current_user = {"username": "GUEST", "role": "viewer"}

        # AI detectors
        self.event_detector = EventDetector()

        # Camera processors
        self.camera_frames = {}
        self.cameras = []
        self.last_event_time = {} # (camera_id, event_type) -> timestamp
        self._load_cameras()

        self.db.log_audit("SYSTEM", "GUI_START", "Surveillance GUI launched")

        # Layout GUI
        self._build_gui()

        # Refresh detection stats
        self.update_stats()

        # Show login dialog
        self.root.withdraw() # Hide main window until login
        self._show_login()

    def _load_cameras(self):
        for cam in config.CAMERA_CONFIGS:
            if cam.get("enabled", True):
                self.cameras.append(CameraProcessor(cam, self.process_frame, db=self.db))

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
        tk.Button(button_frame, text="View Audit Logs", command=self._view_audit_logs).pack(side=tk.LEFT)
        tk.Button(button_frame, text="Exit", command=self.exit_program).pack(side=tk.RIGHT)

    def start_cameras(self):
        if self.current_user["role"] not in ["admin", "operator"]:
            messagebox.showwarning("Access Denied", "You do not have permission to start cameras.")
            return

        for cam in self.cameras:
            cam.start()
            self.log(f"[{cam.camera_name}] Started ✔")

        self.db.log_audit(self.current_user["username"], "START_ALL_CAMERAS", "Operator started all cameras")

    def stop_cameras(self):
        if self.current_user["role"] not in ["admin", "operator"]:
            messagebox.showwarning("Access Denied", "You do not have permission to stop cameras.")
            return

        for cam in self.cameras:
            cam.stop()
        self.log("[SYSTEM] All cameras stopped")

        self.db.log_audit(self.current_user["username"], "STOP_ALL_CAMERAS", "Operator stopped all cameras")

    def exit_program(self):
        self.db.log_audit(self.current_user["username"], "GUI_EXIT", "Application closed")
        self.stop_cameras()
        self.root.quit()

    def process_frame(self, camera_id, frame):
        """Handle each incoming frame: display + detect (Privacy-First)."""
        try:
            cam = next(c for c in config.CAMERA_CONFIGS if c["id"] == camera_id)
            idx = config.CAMERA_CONFIGS.index(cam)

            # Detect non-identifying events (Section 032, 033)
            events = self.event_detector.detect_events(frame)

            # Draw overlays and log events
            for event in events:
                x1, y1, x2, y2 = event['bbox']
                color = (0, 255, 0) if event['type'] == 'motion' else (0, 0, 255)
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(frame, f"{event['type']} ({event['confidence']:.2f})",
                            (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

                # Rate limited logging (Section 125)
                cooldown_key = (camera_id, event['type'])
                current_time = time.time()
                last_time = self.last_event_time.get(cooldown_key, 0)

                if current_time - last_time > config.DETECTION_INTERVAL_SECONDS:
                    if event['confidence'] > 0.5:
                        self.db.log_event(camera_id, event['type'], event['details'], event['confidence'])
                        self.log(f"[{cam['name']}] {event['type'].upper()} detected")
                        self.last_event_time[cooldown_key] = current_time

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

    def _view_audit_logs(self):
        if self.current_user["role"] != "admin":
            messagebox.showwarning("Access Denied", "Only administrators can view audit logs.")
            return

        logs_win = tk.Toplevel(self.root)
        logs_win.title("Audit Logs")
        logs_win.geometry("800x600")

        tree = ttk.Treeview(logs_win, columns=("ID", "Time", "User", "Action", "Details"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Time", text="Time")
        tree.heading("User", text="User")
        tree.heading("Action", text="Action")
        tree.heading("Details", text="Details")
        tree.pack(fill=tk.BOTH, expand=True)

        logs = self.db.get_audit_logs(limit=100)
        for log in logs:
            tree.insert("", tk.END, values=log)

        self.db.log_audit(self.current_user["username"], "VIEW_AUDIT_LOGS", "Operator viewed audit logs")

    def _show_login(self):
        login_win = tk.Toplevel(self.root)
        login_win.title("Security Login")
        login_win.geometry("300x200")
        login_win.configure(bg="gray20")
        login_win.protocol("WM_DELETE_WINDOW", self.exit_program)

        tk.Label(login_win, text="Username:", bg="gray20", fg="white").pack(pady=5)
        user_ent = tk.Entry(login_win)
        user_ent.pack(pady=5)
        user_ent.insert(0, "admin")

        tk.Label(login_win, text="Password:", bg="gray20", fg="white").pack(pady=5)
        pass_ent = tk.Entry(login_win, show="*")
        pass_ent.pack(pady=5)
        pass_ent.insert(0, "admin123")

        def do_login():
            user = self.db.authenticate_user(user_ent.get(), pass_ent.get())
            if user:
                self.current_user = {"username": user[0], "role": user[1]}
                self.db.log_audit(user[0], "LOGIN_SUCCESS", f"User logged in as {user[1]}")
                login_win.destroy()
                self.root.deiconify() # Show main window
                self.start_cameras()
            else:
                messagebox.showerror("Login Failed", "Invalid username or password")
                self.db.log_audit("GUEST", "LOGIN_FAILURE", f"Failed login attempt for {user_ent.get()}")

        tk.Button(login_win, text="Login", command=do_login).pack(pady=10)

    def update_stats(self):
        stats = self.db.get_event_stats()
        self.stats_label.config(
            text=f"Motion: {stats['motion']} | Person Presence: {stats['person_presence']} | Total Events: {stats['total']}"
        )
        # Also run periodic purge (Section 017)
        self.db.purge_old_data(config.RETENTION_DAYS)
        self.root.after(5000, self.update_stats)

def main():
    root = tk.Tk()
    app = SurveillanceGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()


