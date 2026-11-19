import os
import threading
from collections import Counter
from pathlib import Path

import clip
import cv2
import numpy as np
import torch
from PIL import Image
from ultralytics import YOLOWorld

BASE_DIR = Path(__file__).resolve().parent.parent
WEIGHTS_DIR = BASE_DIR / "weights"
MODEL_PATH = WEIGHTS_DIR / os.getenv("VISION_MODEL", "yolov8s-worldv2.pt")

# Minimum detector confidence for a box to be considered (0-1).
CONFIDENCE = float(os.getenv("VISION_CONFIDENCE", "0.25"))

# Second-stage check: CLIP looks at each cropped box and may rename it
# when it is at least this sure AND gives the detector's label less
# than RELABEL_MAX_ORIGINAL probability.
RELABEL_MIN_CONFIDENCE = float(os.getenv("VISION_RELABEL_MIN", "0.6"))
RELABEL_MAX_ORIGINAL = 0.1

# Ignore boxes covering almost the whole frame (usually background).
MAX_BOX_AREA = 0.85

# label -> description. The label is what the user sees; the
# description is what the AI models are told to look for. Edit freely.
CLASSES = {
    # Toxicology / evidence items
    "blister pack": "blister pack of pills",
    "pill": "single pill or tablet",
    "capsule": "medicine capsule",
    "pill bottle": "pill bottle",
    "medicine box": "medicine box packaging",
    "syringe": "syringe",
    "needle": "hypodermic needle",
    "vial": "small glass vial",
    "glass bottle": "glass bottle",
    "plastic bag": "small plastic bag",
    "powder": "white powder",
    "spoon": "spoon",
    "lighter": "cigarette lighter",
    "pipe": "smoking pipe",
    "test tube": "test tube",
    "glove": "latex glove",
    "envelope": "paper envelope",
    # Common objects
    "person": "person",
    "hand": "human hand",
    "face": "human face",
    "phone": "smartphone",
    "cup": "cup",
    "mug": "mug",
    "can": "drink can",
    "bottle": "plastic water bottle",
    "laptop": "laptop computer",
    "keyboard": "computer keyboard",
    "mouse": "computer mouse",
    "pen": "pen",
    "book": "book",
    "paper": "sheet of paper",
    "box": "cardboard box",
    "bag": "handbag",
    "wallet": "wallet",
    "key": "key",
    "knife": "knife",
    "scissors": "scissors",
    "watch": "wristwatch",
    "glasses": "eyeglasses",
    "chair": "chair",
    "table": "table",
}

LABELS = list(CLASSES)
DESCRIPTIONS = [CLASSES[label] for label in LABELS]

_lock = threading.Lock()

# Ultralytics resolves weights/clip relative to the working directory,
# so load both models from the project root.
_cwd = os.getcwd()
try:
    os.chdir(BASE_DIR)
    WEIGHTS_DIR.mkdir(exist_ok=True)

    detector = YOLOWorld(str(MODEL_PATH))
    detector.set_classes(DESCRIPTIONS)

    clip_model, clip_preprocess = clip.load(
        "ViT-B/32",
        device="cpu",
        download_root=str(WEIGHTS_DIR / "clip")
    )
    clip_model.eval()

    with torch.no_grad():
        _text = clip_model.encode_text(
            clip.tokenize([f"a photo of a {d}" for d in DESCRIPTIONS])
        )
        TEXT_FEATURES = _text / _text.norm(dim=-1, keepdim=True)
finally:
    os.chdir(_cwd)


def _clip_scores(frame, boxes):
    """Return a CLIP probability vector over LABELS for each box crop."""
    height, width = frame.shape[:2]
    crops = []

    for x1, y1, x2, y2 in boxes:
        # Add a little context around the object.
        pad_x = int((x2 - x1) * 0.05)
        pad_y = int((y2 - y1) * 0.05)
        crop = frame[
            max(0, y1 - pad_y):min(height, y2 + pad_y),
            max(0, x1 - pad_x):min(width, x2 + pad_x)
        ]
        rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
        crops.append(clip_preprocess(Image.fromarray(rgb)))

    with torch.no_grad():
        image_features = clip_model.encode_image(torch.stack(crops))
        image_features /= image_features.norm(dim=-1, keepdim=True)
        logits = 100.0 * image_features @ TEXT_FEATURES.T

    return logits.softmax(dim=-1)


def analyze_frame(image_bytes: bytes):
    data = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(data, cv2.IMREAD_COLOR)

    if frame is None:
        raise ValueError("Invalid camera image")

    height, width = frame.shape[:2]

    if max(height, width) > 1920:
        raise ValueError("Image dimensions too large")

    # Models are shared across requests; process one frame at a time.
    with _lock:
        result = detector.predict(
            frame,
            conf=CONFIDENCE,
            verbose=False
        )[0]

        candidates = []

        for box, cls, conf in zip(
            result.boxes.xyxy.tolist(),
            result.boxes.cls.tolist(),
            result.boxes.conf.tolist()
        ):
            x1, y1, x2, y2 = [int(round(v)) for v in box]

            if x2 - x1 < 4 or y2 - y1 < 4:
                continue

            if (x2 - x1) * (y2 - y1) > width * height * MAX_BOX_AREA:
                continue

            candidates.append(([x1, y1, x2, y2], int(cls), conf))

        scores = (
            _clip_scores(frame, [c[0] for c in candidates])
            if candidates else []
        )

    detections = []

    for (box, cls, conf), probs in zip(candidates, scores):
        label = LABELS[cls]
        detector_label = label
        best = int(probs.argmax())
        best_prob = float(probs[best])

        if (
            best != cls
            and best_prob >= RELABEL_MIN_CONFIDENCE
            and float(probs[cls]) < RELABEL_MAX_ORIGINAL
        ):
            label = LABELS[best]
            conf = best_prob

        detections.append({
            "label": label,
            "confidence": round(conf, 3),
            "box": box,
            "detector_label": detector_label,
            "verified_by_clip": label == LABELS[best],
        })

    detections.sort(key=lambda d: d["confidence"], reverse=True)

    return {
        "mode": "open_vocabulary_detection",
        "width": width,
        "height": height,
        "count": len(detections),
        "summary": dict(Counter(d["label"] for d in detections)),
        "detections": detections,
        "requires_expert_review": True
    }
