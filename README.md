# Privacy-First Security Event Monitoring System

An on-device, offline-first surveillance system focused on privacy and non-biometric monitoring.

## 🛡️ Privacy-First Principles

- **No Biometrics**: Facial recognition and persistent identity profiling are strictly prohibited.
- **Data Minimization**: Stores generic security events (motion, person presence) rather than personal identities.
- **Privacy Masking**: Configurable zones to black out sensitive areas (neighboring properties, etc.) before any processing.
- **Audit Logging**: Every system action and operator access is logged for accountability.
- **Automated Retention**: Built-in 30-day retention policy with automatic daily purging of old data.

## 🚀 Features

- **Multi-Camera Support**: Process up to 5 RTSP camera feeds simultaneously.
- **Event Detection**: Background subtraction for motion and HOG-based person silhouette detection.
- **Role-Based Access Control (RBAC)**: Different permissions for Admin, Operator, and Viewer roles.
- **Offline Processing**: 100% local, no internet or cloud connectivity required.
- **CPU Optimized**: Designed to run on standard desktop/laptop hardware without a GPU.

## 🛠️ Configuration

Edit `config.py`:

- **CAMERA_CONFIGS**: Add your camera RTSP URLs.
- **RETENTION_DAYS**: Set how long to keep event data (default: 30 days).
- **PRIVACY_MASKS**: Define normalized polygon coordinates to mask sensitive areas.
- **FRAME_SKIP**: Optimize performance by processing every Nth frame.

## 📊 Database Schema

The system logs to `surveillance.db` (SQLite):
- `events`: timestamp, camera_id, type (motion/person), confidence, clip_path.
- `audit_logs`: timestamp, user, action, details.
- `users`: local RBAC user accounts.

## 🚀 Quick Start

1. **Configure Cameras** in `config.py`.
2. **Launch GUI**: `python surveillance_gui.py`.
3. **Login**: Use default admin credentials (`admin` / `admin123`).
4. **Monitor**: View live feeds and triage events in real-time.

## ⚖️ Legal Disclaimer

This system is designed for lawful security monitoring and incident awareness. Ensure compliance with local laws regarding public signage, notice, and data subject rights.
