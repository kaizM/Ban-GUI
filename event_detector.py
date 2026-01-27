import cv2
import numpy as np
import time

class EventDetector:
    def __init__(self, motion_sensitivity=1000):
        # Background subtractor for motion detection
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=500, varThreshold=50, detectShadows=True
        )
        self.motion_sensitivity = motion_sensitivity

        # HOG descriptor for person detection (non-identifying)
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

    def detect_events(self, frame):
        """
        Detects motion and non-identifying objects (people) in the frame.
        Returns a list of detected events.
        """
        events = []

        # 1. Motion Detection
        fg_mask = self.bg_subtractor.apply(frame)
        # Remove shadows (gray pixels)
        _, fg_mask = cv2.threshold(fg_mask, 250, 255, cv2.THRESH_BINARY)

        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)

        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            area = cv2.contourArea(contour)
            if area > self.motion_sensitivity:
                x, y, w, h = cv2.boundingRect(contour)
                events.append({
                    "type": "motion",
                    "bbox": (x, y, x + w, y + h),
                    "confidence": min(1.0, area / 10000.0),
                    "details": f"Area: {int(area)}px"
                })

        # 2. Person Detection (CPU-Light, Non-Identity)
        # Only run if motion is detected to save CPU, or every N frames
        if events:
            # Resize for faster HOG
            small_frame = cv2.resize(frame, (0,0), fx=0.5, fy=0.5)
            rects, weights = self.hog.detectMultiScale(small_frame, winStride=(8,8), padding=(8,8), scale=1.05)

            for (x, y, w, h), weight in zip(rects, weights):
                if weight > 0.7: # Confidence threshold
                    # Scale back up
                    events.append({
                        "type": "person_presence",
                        "bbox": (x*2, y*2, (x+w)*2, (y+h)*2),
                        "confidence": float(weight),
                        "details": "Person-like silhouette detected"
                    })

        return events

    def apply_mask(self, frame, mask_polygons):
        """
        Applies privacy masks to the frame by blacking out masked areas.
        mask_polygons: list of polygons, where each polygon is a list of (x, y) normalized coordinates.
        """
        if not mask_polygons:
            return frame

        h, w = frame.shape[:2]
        mask = np.ones((h, w), dtype=np.uint8) * 255

        for poly in mask_polygons:
            # Convert normalized to pixel coordinates
            pts = np.array([(int(p[0] * w), int(p[1] * h)) for p in poly], np.int32)
            cv2.fillPoly(mask, [pts], 0)

        # Apply mask to frame
        masked_frame = cv2.bitwise_and(frame, frame, mask=mask)
        return masked_frame
