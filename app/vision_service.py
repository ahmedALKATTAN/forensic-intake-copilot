"""Local-only camera frame analysis for CLIMS Evidence Vision.

Without VISION_MODEL_PATH: contours are *unclassified object candidates*, not
forensic evidence identities or reliable counts.
With a custom locally trained Ultralytics YOLO model: model class labels appear.
No network/model downloads are initiated by this module.
"""
import os
from pathlib import Path
from functools import lru_cache

import cv2
import numpy as np

MAX_BYTES = 5 * 1024 * 1024
MAX_DIMENSION = 1920


@lru_cache(maxsize=1)
def get_detector():
    path = os.getenv("VISION_MODEL_PATH")
    if not path:
        return None
    local_path = Path(path).expanduser().resolve()
    if not local_path.is_file():
        raise RuntimeError("VISION_MODEL_PATH must point to existing local weights")
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError("Install ultralytics for custom-model detection") from exc
    return YOLO(str(local_path))


def analyze_frame(image_bytes: bytes) -> dict:
    if not image_bytes or len(image_bytes) > MAX_BYTES:
        raise ValueError("Image must be between 1 byte and 5 MB")

    frame = cv2.imdecode(np.frombuffer(image_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("Invalid image")
    height, width = frame.shape[:2]
    if max(height, width) > MAX_DIMENSION:
        raise ValueError("Image dimensions exceed 1920 pixels")

    detector = get_detector()
    if detector is not None:
        result = detector.predict(frame, conf=0.35, verbose=False)[0]
        detections = []
        for box in result.boxes:
            x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
            detections.append({
                "label": result.names[int(box.cls[0])],
                "confidence": round(float(box.conf[0]), 3),
                "box": [x1, y1, x2, y2],
            })
        mode = "custom_model"
    else:
        # Provisional foreground detection, most useful with a plain background.
        # Not a trained classifier; contour boxes can merge or split physical items.
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (7, 7), 0)
        edges = cv2.Canny(gray, 55, 130)
        edges = cv2.morphologyEx(
            edges, cv2.MORPH_CLOSE, np.ones((5, 5), dtype=np.uint8)
        )
        contours, _ = cv2.findContours(
            edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        min_area = width * height * 0.002
        detections = []
        for contour in sorted(contours, key=cv2.contourArea, reverse=True):
            area = cv2.contourArea(contour)
            if area < min_area or area > width * height * 0.85:
                continue
            x, y, w, h = cv2.boundingRect(contour)
            detections.append({
                "label": "unclassified_object_candidate",
                "confidence": None,
                "box": [x, y, x + w, y + h],
            })
            if len(detections) >= 30:
                break
        mode = "contour_demo"

    return {
        "mode": mode,
        "frame_width": width,
        "frame_height": height,
        "detections": detections,
        "candidate_count": len(detections),
        "requires_expert_review": True,
        "notice": (
            "Custom model labels require expert confirmation. Appearance alone "
            "cannot establish a substance's chemical identity."
            if mode == "custom_model"
            else "Unclassified contour candidates only; no package, pill or "
                 "substance identification is performed."
        ),
    }
