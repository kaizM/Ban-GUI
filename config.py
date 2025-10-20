from pathlib import Path

# ======== SYSTEM PATHS ========
ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
OUTPUT_DIR = ROOT_DIR / "output"
DATABASE_PATH = ROOT_DIR / "surveillance.db"

# Ban list folders
BANNED_FACES_DIR = DATA_DIR / "banned_faces"
BANNED_PLATES_DIR = DATA_DIR / "banned_plates"

# Create folders if they don't exist
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
BANNED_FACES_DIR.mkdir(parents=True, exist_ok=True)
BANNED_PLATES_DIR.mkdir(parents=True, exist_ok=True)

# ======== CAMERA SETTINGS ========
USERNAME = "admin"
PASSWORD = "Patan%402020"
NVR_IP = "192.168.0.5"
RTSP_PORT = 1050

def rtsp(channel):
    return f"rtsp://{USERNAME}:{PASSWORD}@{NVR_IP}:{RTSP_PORT}/Streaming/Channels/{channel}"

CAMERAS = [
    {"id": 1, "name": "Cashier Left", "rtsp_url": rtsp(101), "type": "face"},
    {"id": 3, "name": "Cashier Right", "rtsp_url": rtsp(301), "type": "face"},
    {"id": 19, "name": "Outside Left", "rtsp_url": rtsp(1901), "type": "plate"},
    {"id": 21, "name": "Outside Middle", "rtsp_url": rtsp(2101), "type": "plate"},
    {"id": 23, "name": "Outside Right", "rtsp_url": rtsp(2301), "type": "plate"},
]

# ======== PERFORMANCE ========
FRAME_SKIP = 2
RECONNECT_DELAY = 3
MAX_STORAGE_GB = 50

# ======== ALERT SETTINGS ========
ENABLE_AUDIO_ALERTS = True
ALERT_SOUND = "alert.wav"
