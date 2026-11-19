
from pathlib import Path
from threading import Lock

import cv2
import numpy as np
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "yolo11s.pt"

if not MODEL_PATH.exists():
    raise RuntimeError(
        f"YOLO model not found: {MODEL_PATH}"
    )

# General object detection model
model = YOLO(str(MODEL_PATH))
model_lock = Lock()

# Human-friendly names
DISPLAY_NAMES = {
    "cell phone": "Phone",
    "remote": "Remote Control",
    "laptop": "Laptop",
    "keyboard": "Keyboard",
    "mouse": "Computer Mouse",
    "book": "Book",
    "bottle": "Bottle",
    "cup": "Cup",
    "scissors": "Scissors"
}

CONFIDENCE_THRESHOLD = 0.45


def analyze_frame(image_bytes: bytes):

    if not image_bytes:
        raise ValueError("Empty image")

    if len(image_bytes) > 5 * 1024 * 1024:
        raise ValueError("Image too large")

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    frame = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if frame is None:
        raise ValueError("Invalid image")

    height, width = frame.shape[:2]

    if max(height, width) > 1920:
        raise ValueError("Image dimensions too large")

    with model_lock:

        results = model.predict(
            source=frame,
            imgsz=960,
            conf=CONFIDENCE_THRESHOLD,
            iou=0.45,
            device="cpu",
            verbose=False
        )

    detections = []

    for result in results:

        for box in result.boxes:

            class_id = int(box.cls[0].item())
            confidence = float(box.conf[0].item())

            raw_name = result.names[class_id]

            object_name = DISPLAY_NAMES.get(
                raw_name,
                raw_name.replace("_", " ").title()
            )

            x1, y1, x2, y2 = [
                int(value)
                for value in box.xyxy[0].tolist()
            ]

            detections.append({
                "label": object_name,
                "confidence": round(
                    confidence, 3
                ),
                "box": [
                    x1, y1, x2, y2
                ]
            })

    return {
        "mode": "yolo11",
        "width": width,
        "height": height,
        "count": len(detections),
        "detections": detections,
        "requires_expert_review": True
    }
