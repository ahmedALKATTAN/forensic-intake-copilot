
from pathlib import Path
from threading import Lock

import cv2
import numpy as np
from ultralytics import YOLOWorld

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "yolov8s-world.pt"

OBJECT_CLASSES = [
    "a cell phone",
    "a pencil",
    "a pen",
    "a tablet computer",
    "a medicine pill",
    "a medicine capsule",
    "a paper envelope",
    "a cardboard box",
    "a plastic bag",
    "a sealed package",
    "a medicine bottle"
]

DISPLAY_NAMES = {
    "a cell phone": "Phone",
    "a pencil": "Pencil",
    "a pen": "Pen",
    "a tablet computer": "Tablet computer",
    "a medicine pill": "Pill",
    "a medicine capsule": "Capsule",
    "a paper envelope": "Envelope",
    "a cardboard box": "Box",
    "a plastic bag": "Plastic bag",
    "a sealed package": "Package",
    "a medicine bottle": "Medicine bottle"
}

# Load only the previously downloaded local model.
if not MODEL_PATH.is_file():
    raise RuntimeError(
        f"YOLO model missing: {MODEL_PATH}. "
        "Download the model before starting the server."
    )

model = YOLOWorld(str(MODEL_PATH))
model.set_classes(OBJECT_CLASSES)

model_lock = Lock()


def analyze_frame(image_bytes: bytes):
    if not image_bytes or len(image_bytes) > 5 * 1024 * 1024:
        raise ValueError("Invalid image size")

    image_array = np.frombuffer(
        image_bytes, dtype=np.uint8
    )

    frame = cv2.imdecode(
        image_array, cv2.IMREAD_COLOR
    )

    if frame is None:
        raise ValueError("Unable to decode camera frame")

    height, width = frame.shape[:2]

    if max(height, width) > 1920:
        raise ValueError("Image dimensions too large")

    # Protect the shared model from concurrent predictions.
    with model_lock:
        results = model.predict(
            source=frame,
            device="cpu",
            imgsz=640,
            conf=0.20,
            iou=0.45,
            verbose=False
        )

    detections = []

    for result in results:
        if result.boxes is None:
            continue

        for box in result.boxes:
            class_id = int(box.cls[0].item())
            confidence = float(box.conf[0].item())

            x1, y1, x2, y2 = [
                int(value)
                for value in box.xyxy[0].tolist()
            ]

            raw_name = result.names[class_id]
            object_name = DISPLAY_NAMES.get(
                raw_name, raw_name
            )

            detections.append({
                "label": object_name,
                "confidence": round(confidence, 3),
                "box": [x1, y1, x2, y2]
            })

    return {
        "mode": "yolo_world",
        "width": width,
        "height": height,
        "count": len(detections),
        "detections": detections,
        "requires_expert_review": True
    }
