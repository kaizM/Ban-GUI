import sqlite3
import os
from datetime import datetime


class SurveillanceDB:
    def __init__(self, db_path="surveillance.db"):
        self.db_path = db_path
        self._create_tables()

    # ---------------- DATABASE SETUP ---------------- #
    def _create_tables(self):
        """Create all required tables if not exist."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()

            # ✅ Detections table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    camera_name TEXT,
                    event_type TEXT,
                    value TEXT,
                    confidence REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # ✅ Ban list table (faces + plates)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS banlist (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT NOT NULL,        -- face OR plate
                    value TEXT,                -- plate number or unique ID
                    image_path TEXT,           -- preview image
                    notes TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.commit()

    # ---------------- DETECTION LOGGING ---------------- #
    def log_detection(self, camera_name, event_type, value, confidence=0.0):
        """Log detection events into DB."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO detections (camera_name, event_type, value, confidence)
                VALUES (?, ?, ?, ?)
            """, (camera_name, event_type, value, confidence))
            conn.commit()

    def get_detection_stats(self):
        """Return summary of detections."""
        stats = {"faces": 0, "plates": 0, "alerts": 0}
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()

            cur.execute("SELECT COUNT(*) FROM detections WHERE event_type='face'")
            stats["faces"] = cur.fetchone()[0]

            cur.execute("SELECT COUNT(*) FROM detections WHERE event_type='plate'")
            stats["plates"] = cur.fetchone()[0]

            cur.execute("SELECT COUNT(*) FROM detections WHERE event_type LIKE 'alert%'")
            stats["alerts"] = cur.fetchone()[0]

        return stats

    # ---------------- BANLIST MANAGEMENT ---------------- #
    def add_ban_entry(self, entry_type, value, image_path, notes=""):
        """Add a banned face or plate."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO banlist (type, value, image_path, notes)
                VALUES (?, ?, ?, ?)
            """, (entry_type, value, image_path, notes))
            conn.commit()

    def remove_ban_entry(self, entry_id):
        """Remove from banlist."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM banlist WHERE id=?", (entry_id,))
            conn.commit()

    def get_banlist(self, entry_type=None):
        """Get full banlist, optionally filter by type."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            if entry_type:
                cur.execute("SELECT * FROM banlist WHERE type=?", (entry_type,))
            else:
                cur.execute("SELECT * FROM banlist")
            return cur.fetchall()

    def is_banned_plate(self, plate_number):
        """Check if license plate is on ban list."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM banlist WHERE type='plate' AND value=?", (plate_number,))
            return cur.fetchone() is not None

    def is_banned_face(self, face_id):
        """Check if face is banned."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM banlist WHERE type='face' AND value=?", (face_id,))
            return cur.fetchone() is not None
