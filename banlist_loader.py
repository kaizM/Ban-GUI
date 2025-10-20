import os
import json
from pathlib import Path
import imagehash
from PIL import Image
import config

BANLIST_JSON = config.DATA_DIR / "banlist.json"

class BanListLoader:
    def __init__(self):
        self.banned_faces = {}   # hash -> id
        self.banned_plates = {}  # plate text -> reason
        self.load_banlist()

    def load_banlist(self):
        print("[banlist] Loading banned data...")

        # Load plate numbers from JSON
        if BANLIST_JSON.exists():
            with open(BANLIST_JSON, "r") as f:
                data = json.load(f)
                self.banned_plates = data.get("plates", {})
        else:
            print("[banlist] No banlist.json found, skipping...")

        # Load and hash banned face images
        for img_path in config.BANNED_FACES_DIR.glob("*.*"):
            try:
                img = Image.open(img_path)
                face_hash = str(imagehash.average_hash(img))
                self.banned_faces[face_hash] = str(img_path)
            except Exception as e:
                print(f"[banlist] Failed to load {img_path}: {e}")

        print(f"[banlist] Loaded {len(self.banned_faces)} banned faces.")
        print(f"[banlist] Loaded {len(self.banned_plates)} banned plates.")

    def is_banned_face(self, face_image):
        """Check if a detected face matches any banned face hash"""
        try:
            hash_to_check = str(imagehash.average_hash(Image.fromarray(face_image)))
            for banned_hash in self.banned_faces:
                if self.hamming_distance(hash_to_check, banned_hash) <= 5:
                    return True, self.banned_faces[banned_hash]
        except:
            pass
        return False, None

    def is_banned_plate(self, plate_text):
        """Check if a detected plate is banned"""
        return plate_text in self.banned_plates

    def hamming_distance(self, hash1, hash2):
        return sum(c1 != c2 for c1, c2 in zip(hash1, hash2))


banlist = BanListLoader()
