
import cv2
import numpy as np


def analyze_frame(image_bytes: bytes):
    data = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(data, cv2.IMREAD_COLOR)

    if frame is None:
        raise ValueError("Invalid camera image")

    height, width = frame.shape[:2]

    if max(height, width) > 1920:
        raise ValueError("Image dimensions too large")

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)

    edges = cv2.Canny(blurred, 55, 130)

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    detections = []

    for contour in contours:
        area = cv2.contourArea(contour)

        if area < width * height * 0.002:
            continue

        if area > width * height * 0.85:
            continue

        x, y, w, h = cv2.boundingRect(contour)

        detections.append({
            "label": "Object candidate",
            "box": [x, y, x + w, y + h]
        })

    return {
        "mode": "object_detection_demo",
        "width": width,
        "height": height,
        "count": len(detections),
        "detections": detections,
        "requires_expert_review": True
    }
