import cv2
import numpy as np
from insightface.app import FaceAnalysis
from PIL import Image
import imagehash
import os
import config

class FaceDetector:
    def __init__(self, banlist):
        self.banlist = banlist  # list of banned faces from database
        self.app = FaceAnalysis(providers=['CPUExecutionProvider'])
        self.app.prepare(ctx_id=0, det_size=(640, 640))

    def detect_faces(self, frame):
        faces_detected = self.app.get(frame)

        results = []
        for face in faces_detected:
            bbox = face.bbox.astype(int)
            embedding = face.embedding
            face_img = frame[bbox[1]:bbox[3], bbox[0]:bbox[2]]

            ban_match = self.check_banlist(face_img)

            results.append({
                "type": "face",
                "bbox": bbox,
                "embedding": embedding,
                "is_banned": ban_match["is_banned"],
                "ban_id": ban_match["ban_id"],
                "ban_name": ban_match["ban_name"],
                "ban_note": ban_match["ban_note"],
            })
        return results

    def check_banlist(self, face_img):
        try:
            face_pil = Image.fromarray(cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB))
            face_hash = str(imagehash.average_hash(face_pil))
        except:
            return {"is_banned": False}

        for item in self.banlist:
            if item["type"] == "face":
                # simple hash comparison
                if item["image_hash"] == face_hash:
                    return {
                        "is_banned": True,
                        "ban_id": item["id"],
                        "ban_name": item["name"],
                        "ban_note": item["note"]
                    }
        return {"is_banned": False}
