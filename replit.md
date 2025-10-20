# Surveillance System

A surveillance system for Texas/USA license plate detection and facial recognition, adapted for Replit. All data is stored locally in SQLite database.

## Overview

This project processes RTSP camera feeds to detect:
- **License Plates**: Texas/USA format recognition using Tesseract OCR
- **Faces**: AI-powered face detection with InsightFace
- **Local Storage**: All detections stored in local SQLite database (`surveillance.db`)

## Architecture

### Core Components

- **Flask Web App** (`app.py`): Web interface replacing original Tkinter GUI
- **Database** (`database.py`): SQLite logging system
- **Camera Processor** (`camera_processor.py`): Multi-threaded RTSP stream handler
- **Plate Detector** (`plate_detector.py`): Tesseract OCR with regex validation
- **Face Detector** (`face_detector.py`): InsightFace-based detection with embedding generation

### Original Desktop Files (Not Used in Web Version)
- `surveillance_gui.py`: Original Tkinter GUI (Windows desktop)
- `main.py`: Original command-line interface
- Windows batch files and documentation

## Configuration

Currently configured cameras in `config.py`:
- **Camera 1**: rtsp://gngpalacios.alibiddns.com:1050/1
- **Camera 319**: rtsp://gngpalacios.alibiddns.com:1050/319
- **Camera 23**: rtsp://gngpalacios.alibiddns.com:1050/23
- **Camera 21**: rtsp://gngpalacios.alibiddns.com:1050/21

Settings:
- `FRAME_SKIP = 3` - Process every 3rd frame for efficiency
- `DETECTION_INTERVAL_SECONDS = 2` - Minimum time between detections
- `MIN_FACE_CONFIDENCE = 0.5` - Face detection threshold
- `MIN_PLATE_CONFIDENCE = 0.6` - Plate detection threshold

## How to Use

1. **Configure Cameras**: Edit camera RTSP URLs in `config.py`
2. **Access Web Interface**: Open the Replit preview
3. **Start Surveillance**: Click the green "START SURVEILLANCE" button
4. **Monitor Detections**: View real-time detections in the log
5. **Stop System**: Click the red "STOP SURVEILLANCE" button

## API Endpoints

- `GET /` - Web interface
- `POST /api/start` - Start surveillance system
- `POST /api/stop` - Stop surveillance system
- `GET /api/stats` - Get current statistics and recent detections
- `GET /api/config` - Get system configuration

## Tech Stack

- **Backend**: Flask, Python 3.11
- **AI/ML**: InsightFace (face detection), Tesseract OCR (plate recognition)
- **Computer Vision**: OpenCV
- **Database**: SQLite
- **Frontend**: HTML/CSS/JavaScript

## Dependencies

- flask
- flask-cors
- opencv-python
- numpy
- pytesseract
- insightface
- onnxruntime
- Pillow
- tesseract (system dependency)

## Notes

- The system is designed for RTSP camera feeds (not local video files)
- All processing happens server-side
- Detection data is stored in `surveillance.db` (SQLite)
- The web interface polls for updates every 2-5 seconds
- This is adapted from a Windows desktop application for cloud deployment

## Local Storage

All detections are stored locally in `surveillance.db` (SQLite database):
- Face detections with unique IDs and confidence scores
- License plate detections with plate numbers
- Timestamps and camera IDs for all detections
- The database file persists in your Replit workspace

## Recent Changes

**2025-10-09**: Initial Replit setup
- Created Flask web interface for browser-based access
- Configured cameras to connect to gngpalacios.alibiddns.com:1050
- Set up 4 camera streams (Front, Side, Back, Side 2)
- Installed Python 3.11, OpenCV, InsightFace, Tesseract OCR
- All detections stored locally in SQLite database
- Maintained original detection logic and algorithms
