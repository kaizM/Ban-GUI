import sqlite3
import os
from datetime import datetime, timedelta
import hashlib

class SurveillanceDB:
    def __init__(self, db_path="surveillance.db"):
        self.db_path = db_path
        self._create_tables()

    def _create_tables(self):
        """Create all required tables if not exist."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()

            # Drop old tables if they exist (migration to privacy-first)
            # In a real production system, we might want to migrate data,
            # but here we are explicitly removing biometric/identifying data.
            cur.execute("DROP TABLE IF EXISTS detections")
            cur.execute("DROP TABLE IF EXISTS banlist")

            # Events table (Privacy-first)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    camera_id INTEGER,
                    event_type TEXT,
                    details TEXT,
                    confidence REAL,
                    clip_path TEXT,
                    integrity_hash TEXT,
                    time_trust INTEGER DEFAULT 1
                )
            """)

            # Audit logs table (Section 009)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    user_id TEXT,
                    action TEXT,
                    details TEXT,
                    reason_code TEXT
                )
            """)

            # Users table (RBAC - Section 008)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    password_hash TEXT,
                    role TEXT
                )
            """)

            # Default admin (Note: In production use proper bcrypt hashing)
            cur.execute("INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                        ("admin", "admin123", "admin"))
            cur.execute("INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                        ("operator", "operator123", "operator"))

            conn.commit()

    def log_event(self, camera_id, event_type, details, confidence=0.0, clip_path=None):
        """Log a security event without identifying individuals."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            integrity_hash = ""
            if clip_path and os.path.exists(clip_path):
                try:
                    with open(clip_path, "rb") as f:
                        integrity_hash = hashlib.sha256(f.read()).hexdigest()
                except Exception:
                    integrity_hash = "error"

            cur.execute("""
                INSERT INTO events (camera_id, event_type, details, confidence, clip_path, integrity_hash)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (camera_id, event_type, details, confidence, clip_path, integrity_hash))
            conn.commit()

    def log_audit(self, user_id, action, details, reason_code=None):
        """Log system and operator actions for accountability."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO audit_logs (user_id, action, details, reason_code)
                VALUES (?, ?, ?, ?)
            """, (user_id, action, details, reason_code))
            conn.commit()

    def get_recent_events(self, limit=50):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT ?", (limit,))
            return cur.fetchall()

    def get_audit_logs(self, limit=100):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?", (limit,))
            return cur.fetchall()

    def purge_old_data(self, retention_days):
        """Automatically purge old events and clips (Section 017)."""
        cutoff_date = (datetime.now() - timedelta(days=retention_days)).strftime('%Y-%m-%d %H:%M:%S')
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            # Find clips to delete
            cur.execute("SELECT clip_path FROM events WHERE timestamp < ?", (cutoff_date,))
            clips = cur.fetchall()
            for (path,) in clips:
                if path and os.path.exists(path):
                    try:
                        os.remove(path)
                    except Exception:
                        pass

            cur.execute("DELETE FROM events WHERE timestamp < ?", (cutoff_date,))
            deleted_count = cur.rowcount
            cur.execute("DELETE FROM audit_logs WHERE timestamp < ?", (cutoff_date,)) # Optional: purge audit logs too or keep longer
            deleted_count += cur.rowcount
            conn.commit()
            return deleted_count

    def authenticate_user(self, username, password):
        """Basic authentication for RBAC."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("SELECT username, role FROM users WHERE username=? AND password_hash=?", (username, password))
            return cur.fetchone()

    def get_event_stats(self):
        """Return summary of events."""
        stats = {"motion": 0, "person_presence": 0, "total": 0}
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM events WHERE event_type='motion'")
            stats["motion"] = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM events WHERE event_type='person_presence'")
            stats["person_presence"] = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM events")
            stats["total"] = cur.fetchone()[0]
        return stats

    def close(self):
        pass
