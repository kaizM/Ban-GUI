# lpr_matcher.py
import sqlite3
import numpy as np
from PIL import Image
import imagehash
import cv2
import config

def normalize_plate(s: str) -> str:
    return s.upper().replace(" ", "").replace("-", "")

def phash_of_crop(bgr_crop: np.ndarray):
    rgb = cv2.cvtColor(bgr_crop, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(rgb).convert("L")
    return imagehash.phash(img)

def _lev(a: str, b: str) -> int:
    # small Levenshtein for fuzzy
    m, n = len(a), len(b)
    dp = list(range(n+1))
    for i in range(1, m+1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, n+1):
            curv = dp[j]
            dp[j] = min(dp[j]+1, dp[j-1]+1, prev + (a[i-1] != b[j-1]))
            prev = curv
    return dp[n]

def is_banned_match(db_path, plate_text: str | None, plate_crop_bgr: np.ndarray | None):
    """
    Returns (matched: bool, matched_type: str, matched_value: str)
      matched_type: 'text' or 'image' or ''
      matched_value: plate string or image label/hash
    """
    con = sqlite3.connect(db_path)
    cur = con.cursor()

    # 1) text match
    if plate_text:
        t = normalize_plate(plate_text)
        if config.PLATE_TEXT_MATCH_MODE == "exact":
            cur.execute("SELECT plate_text FROM banned_plates_text WHERE plate_text=?", (t,))
            row = cur.fetchone()
            if row:
                con.close()
                return True, "text", row[0]
        else:
            cur.execute("SELECT plate_text FROM banned_plates_text")
            for (p,) in cur.fetchall():
                if _lev(t, p) <= config.PLATE_FUZZY_MAX_DIST:
                    con.close()
                    return True, "text", p

    # 2) image phash match
    if plate_crop_bgr is not None:
        ph = phash_of_crop(plate_crop_bgr)
        cur.execute("SELECT label, phash FROM banned_plates_image")
        for label, phash_str in cur.fetchall():
            try:
                dist = imagehash.hex_to_hash(phash_str) - ph
                if dist <= config.PLATE_IMAGE_PHASH_MAX_DIST:
                    con.close()
                    return True, "image", label or phash_str
            except Exception:
                pass

    con.close()
    return False, "", ""
