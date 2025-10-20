import sqlite3
import os
from datetime import datetime

DB_PATH = "surveillance.db"

# Create required folders
os.makedirs("data/banned_faces", exist_ok=True)
os.makedirs("data/banned_plates", exist_ok=True)

def upgrade_database():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Create banlist table if it doesn't exist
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
    print("✅ Database upgraded successfully. Table 'banlist' is ready.")

if __name__ == "__main__":
    print("🔧 Running database upgrade...")
    upgrade_database()
