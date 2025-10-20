# Windows Installation Guide

## Quick Start (3 Easy Steps)

### Step 1: Install Python
1. Download Python 3.11 from [python.org](https://www.python.org/downloads/)
2. **IMPORTANT**: Check "Add Python to PATH" during installation
3. Complete the installation

### Step 2: Configure Your Cameras
1. Open `config.py` in Notepad
2. Replace the RTSP URLs with your actual camera streams:
   ```python
   CAMERA_CONFIGS = [
       {'id': 1, 'name': 'Front Door', 'rtsp_url': 'rtsp://192.168.1.100:554/stream1', 'enabled': True},
       {'id': 2, 'name': 'Backyard', 'rtsp_url': 'rtsp://192.168.1.101:554/stream1', 'enabled': True},
       # ... configure all 4 cameras
   ]
   ```

### Step 3: Run the Application
**Double-click** `START_SURVEILLANCE.bat` - That's it! 🚀

The system will:
- Install all required libraries automatically
- Open the graphical interface
- Connect to your cameras when you click START

---

## Using the Application

### Main Interface
The GUI shows:
- **START/STOP buttons**: Control the surveillance system
- **Live Statistics**: Real-time face and plate detection counts
- **Detection Log**: Scrolling log of all detections with timestamps
- **Status indicator**: Shows if system is running or stopped

### Starting Surveillance
1. Click **"▶ START SURVEILLANCE"** button
2. System loads AI models (takes 10-15 seconds first time)
3. Cameras connect automatically
4. Detections appear in the log in real-time

### Viewing Detections
- **Live Log**: See detections as they happen in the application
- **Database**: All detections saved to `surveillance.db`
  - Download [DB Browser for SQLite](https://sqlitebrowser.org/) to view database
  - Query by time, camera, plate number, or face ID

### Stopping Surveillance
1. Click **"⬛ STOP SURVEILLANCE"** button
2. System saves final statistics
3. All cameras disconnect safely

---

## Performance Tuning

Edit `config.py` to optimize performance:

```python
# Process every Nth frame (higher = faster, but may miss detections)
FRAME_SKIP = 3  # Try 5 or 10 for 8GB RAM systems

# Minimum seconds between detections per camera
DETECTION_INTERVAL_SECONDS = 2  # Increase to 3 or 5 to reduce load

# Detection confidence thresholds (0.0 to 1.0)
MIN_FACE_CONFIDENCE = 0.5  # Higher = fewer false positives
MIN_PLATE_CONFIDENCE = 0.6  # Higher = only confident plate detections
```

---

## Troubleshooting

### "Python is not installed" error
- Reinstall Python and check "Add Python to PATH"
- Or manually add Python to system PATH

### Cameras not connecting
- Verify RTSP URLs in `config.py` are correct
- Test RTSP stream with VLC media player first
- Check network connectivity to cameras
- Ensure cameras support RTSP protocol

### System running slow
- Increase `FRAME_SKIP` to 5 or 10 in `config.py`
- Increase `DETECTION_INTERVAL_SECONDS` to 3 or 5
- Disable unused cameras (set `enabled: False`)
- Close other applications to free RAM

### No detections showing
- Ensure cameras have clear view of plates/faces
- Check lighting conditions (bright, even lighting works best)
- Adjust confidence thresholds in `config.py`
- For plates, ensure Texas/USA format (ABC-1234, etc.)

---

## Files Included

- **START_SURVEILLANCE.bat** - Double-click to launch (Windows only)
- **surveillance_gui.py** - Main GUI application
- **config.py** - Camera and performance settings
- **surveillance.db** - SQLite database (created on first run)
- **main.py** - Headless version (for advanced users)
- **database.py, plate_detector.py, face_detector.py** - Core modules

---

## Advanced: Creating Desktop Shortcut

1. Right-click `START_SURVEILLANCE.bat`
2. Select "Create shortcut"
3. Right-click the shortcut → Properties
4. Click "Change Icon" (optional: choose camera icon)
5. Move shortcut to Desktop
6. Rename to "Surveillance System"

Now you can start surveillance from your desktop with one click! 🎯

---

## System Requirements

- Windows 10/11 (8GB+ RAM recommended)
- Python 3.11 or higher
- RTSP-compatible cameras (Alibi DVR, Hikvision, Dahua, etc.)
- Internet connection for initial setup (to download AI models)
- Tesseract OCR (included with pytesseract package)

---

## Texas/USA License Plate Formats Detected

✅ ABC-1234 (Standard)  
✅ 123-ABC (Alternate)  
✅ ABC1234 (No dash)  
✅ AB12345 (2 letters + 5 numbers)  
✅ 1234567 (7 digits)

The system automatically validates detected text against these patterns to reduce false positives.

---

## Need Help?

Check the `README.md` file for detailed technical documentation.
