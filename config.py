from pathlib import Path

# ======== SYSTEM PATHS ========
ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
OUTPUT_DIR = ROOT_DIR / "output"
DATABASE_PATH = ROOT_DIR / "surveillance.db"

# Event and Clip storage
EVENTS_DIR = DATA_DIR / "events"
CLIPS_DIR = DATA_DIR / "clips"

# Create folders if they don't exist
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
EVENTS_DIR.mkdir(parents=True, exist_ok=True)
CLIPS_DIR.mkdir(parents=True, exist_ok=True)

# ======== CAMERA SETTINGS ========
USERNAME = "admin"
PASSWORD = "password_placeholder"
NVR_IP = "192.168.0.5"
RTSP_PORT = 554

def rtsp(channel):
    return f"rtsp://{USERNAME}:{PASSWORD}@{NVR_IP}:{RTSP_PORT}/Streaming/Channels/{channel}"

# Unified camera configuration
CAMERA_CONFIGS = [
    {"id": 1, "name": "Cashier Left", "rtsp_url": rtsp(101), "enabled": True},
    {"id": 3, "name": "Cashier Right", "rtsp_url": rtsp(301), "enabled": True},
    {"id": 19, "name": "Outside Left", "rtsp_url": rtsp(1901), "enabled": True},
    {"id": 21, "name": "Outside Middle", "rtsp_url": rtsp(2101), "enabled": True},
    {"id": 23, "name": "Outside Right", "rtsp_url": rtsp(2301), "enabled": True},
]

# ======== PERFORMANCE ========
FRAME_SKIP = 2
RECONNECT_DELAY = 3
MAX_STORAGE_GB = 50
DISPLAY_WIDTH = 640
DISPLAY_HEIGHT = 360
DETECTION_INTERVAL_SECONDS = 2

# ======== PRIVACY & SECURITY ========
RETENTION_DAYS = 30
# Privacy masks: list of polygons (normalized 0-1) per camera
PRIVACY_MASKS = {
    # Example: 1: [[(0,0), (0.2,0), (0.2,0.2), (0,0.2)]]
}

# RBAC ROLES
RBAC_ROLES = {
    "admin": ["view_live", "review_events", "export_clips", "change_config", "view_audit_logs"],
    "operator": ["view_live", "review_events", "export_clips"],
    "viewer": ["view_live"]
}

# ======== ALERT SETTINGS ========
ENABLE_AUDIO_ALERTS = True
ALERT_SOUND = "alert.wav"
