import cv2
import pytesseract
from PIL import Image
import imagehash
import numpy as np

class PlateDetector:
    def __init__(self, banlist):
        self.banlist = banlist  # from database

    def detect_plate(self, frame):
        # Basic plate reading using OCR
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5,5), 0)
        text = pytesseract.image_to_string(blur, config='--psm 8')

        plate_text = ''.join(e for e in text if e.isalnum()).upper()

        if not plate_text:
            return None  # nothing detected

        # Check if this plate is banned
        ban_match = self.check_banlist(frame, plate_text)

        return {
            "type": "plate",
            "plate_text": plate_text,
            "is_banned": ban_match["is_banned"],
            "ban_id": ban_match["ban_id"],
            "ban_name": ban_match["ban_name"],
            "ban_note": ban_match["ban_note"],
        }

    def check_banlist(self, frame, plate_text):
        # Check if plate number matches DB
        for item in self.banlist:
            if item["type"] == "plate":
                # ✅ First: Check text match
                if item["plate_text"] and item["plate_text"] in plate_text:
                    return {
                        "is_banned": True,
                        "ban_id": item["id"],
                        "ban_name": item["name"],
                        "ban_note": item["note"]
                    }
                # ✅ Second: Hash match if image exists
                if item["image_hash"]:
                    try:
                        plate_pil = Image.fromarray(
                            cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                        frame_hash = str(imagehash.average_hash(plate_pil))
                        if frame_hash == item["image_hash"]:
                            return {
                                "is_banned": True,
                                "ban_id": item["id"],
                                "ban_name": item["name"],
                                "ban_note": item["note"]
                            }
                    except:
                        pass
        return {"is_banned": False}
