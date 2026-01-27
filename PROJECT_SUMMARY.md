# 🎯 Privacy-First Monitoring System Ready!

## ✅ What You Have

A **complete, privacy-compliant surveillance system** that:
- Processes up to 5 RTSP camera feeds in the background.
- Detects motion and person presence without identity profiling.
- Enforces privacy masking on raw frames.
- Implements Role-Based Access Control (RBAC) with local login.
- Maintains comprehensive audit logs for all actions.
- Automatically purges old data based on retention policy.
- Runs 100% offline on local hardware.

---

## 🚀 How to Use

### Step 1: Configure Cameras
Open `config.py` and add your camera RTSP URLs:
```python
CAMERA_CONFIGS = [
    {"id": 1, "name": "Front Entrance", "rtsp_url": "rtsp://...", "enabled": True},
    # ...
]
```

### Step 2: Set Privacy Masks
Define sensitive areas to hide in `config.py`:
```python
PRIVACY_MASKS = {
    1: [[(0,0), (0.2,0), (0.2,0.2), (0,0.2)]] # Top-left corner masked
}
```

### Step 3: Run the Application
**Run `python surveillance_gui.py`** or use the provided launcher.

### Step 4: Login and Monitor
Login with `admin` / `admin123`. Watch the event log for motion and presence alerts.

---

## 📂 Core Files

- **`surveillance_gui.py`** ⭐ - Graphical interface with RBAC and Audit viewer.
- **`event_detector.py`** - Privacy-first motion and person detection logic.
- **`camera_processor.py`** - Multi-camera stream handler with masking.
- **`database.py`** - SQLite backend for events, audit logs, and users.
- **`config.py`** - System configuration (edit this!).

---

## ⚖️ Governance and Compliance

- **Non-Biometric**: No facial recognition or plate databases.
- **Auditability**: Every login, start/stop, and footage access is logged.
- **Data Minimization**: Retention defaults to 30 days with auto-purge.
- **Signage**: Ensure physical signage is posted at all camera locations.

---

**Your privacy-first monitoring system is ready for deployment. 🎉**
