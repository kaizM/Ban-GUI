# Local Desktop Surveillance System

A fast, headless surveillance system for Texas/USA license plate detection and facial recognition.

## Features

- **4 Camera Support**: Process 4 RTSP camera feeds simultaneously in background
- **License Plate Detection**: Texas/USA plate recognition with Tesseract OCR + regex validation
- **Facial Recognition**: InsightFace-based face detection with unique ID generation
- **Offline Processing**: All AI processing happens locally on your desktop
- **SQLite Logging**: All detections logged with timestamps and confidence scores
- **Optimized Performance**: Frame skipping and multi-threading for 8GB RAM systems

## Quick Start

### Windows Users (Easiest Method)
1. **Configure Your Cameras** - Edit `config.py`:
   ```python
   CAMERA_CONFIGS = [
       {'id': 1, 'name': 'Front Door', 'rtsp_url': 'rtsp://192.168.1.100:554/stream', 'enabled': True},
       # ... add your 4 camera URLs
   ]
   ```

2. **Launch the Application** - Double-click `START_SURVEILLANCE.bat`

3. **Start Surveillance** - Click the **▶ START** button in the GUI

That's it! Detections appear in real-time. See `INSTALL_WINDOWS.md` for detailed setup.

### Python/Development Mode
1. Configure cameras in `config.py`
2. Run GUI: `python surveillance_gui.py`
3. Or headless: `python main.py`

## Configuration Options

Edit `config.py`:

- **FRAME_SKIP**: Process every Nth frame (default: 3) - increase for better performance
- **DETECTION_INTERVAL_SECONDS**: Minimum time between detections per camera (default: 2s)
- **MIN_FACE_CONFIDENCE**: Minimum confidence for face detection (default: 0.5)
- **MIN_PLATE_CONFIDENCE**: Minimum confidence for plate detection (default: 0.6)

## Texas/USA License Plate Formats Supported

- ABC-1234 (Standard)
- 123-ABC (Alternate)
- ABC1234 (No dash)
- AB12345 (2 letters + 5 numbers)
- 1234567 (7 digits)

## Database Schema

```sql
CREATE TABLE detections (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME,
    camera_id INTEGER,
    detection_type TEXT,  -- 'face' or 'plate'
    face_id TEXT,
    license_plate TEXT,
    vehicle_model TEXT,
    confidence REAL,
    metadata TEXT
)
```

## System Requirements

- Windows Desktop (8GB+ RAM)
- Python 3.11
- CPU-based AI processing (no GPU required)
- RTSP-compatible cameras (Alibi DVR or similar)

## Performance Tips

- Increase `FRAME_SKIP` value for faster processing
- Increase `DETECTION_INTERVAL_SECONDS` to reduce duplicate detections
- Disable unused cameras by setting `enabled: False`
- Close other applications to free up RAM
