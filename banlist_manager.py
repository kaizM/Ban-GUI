import sqlite3
from datetime import datetime
import os

DB_PATH = "surveillance.db"

class BanListManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        os.makedirs("data/banned_faces", exist_ok=True)
        os.makedirs("data/banned_plates", exist_ok=True)
        self._create_table()

    def _create_table(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS banlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT CHECK(type IN ('face', 'plate')) NOT NULL,
                label TEXT NOT NULL,
                image_path TEXT NOT NULL,
                notes TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def add_entry(self, entry_type, label, image_path, notes=""):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO banlist (type, label, image_path, notes, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (entry_type, label, image_path, notes, datetime.now().isoformat()))
        conn.commit()
        conn.close()

    def delete_entry(self, entry_id):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("DELETE FROM banlist WHERE id = ?", (entry_id,))
        conn.commit()
        conn.close()

    def get_all(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT * FROM banlist ORDER BY created_at DESC")
        rows = cur.fetchall()
        conn.close()
        return rows

    def search(self, keyword):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT * FROM banlist WHERE label LIKE ? OR notes LIKE ?", (f"%{keyword}%", f"%{keyword}%"))
        rows = cur.fetchall()
        conn.close()
        return rows
