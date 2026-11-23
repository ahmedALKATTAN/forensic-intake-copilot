import copy
import os
import threading
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import clip
import cv2
import numpy as np
import torch
from PIL import Image
from ultralytics import YOLOWorld

from app.divisions import (
    DEFAULT_DIVISION, DIVISIONS, division_classes, is_evidence_label
)
from app.ocr_service import read_object_text

BASE_DIR = Path(__file__).resolve().parent.parent
WEIGHTS_DIR = BASE_DIR / "weights"
MODEL_PATH = WEIGHTS_DIR / os.getenv("VISION_MODEL", "yolov8s-worldv2.pt")

# Minimum detector confidence for a box to be considered (0-1).
CONFIDENCE = float(os.getenv("VISION_CONFIDENCE", "0.25"))

# Second-stage check: CLIP looks at each cropped box and may rename it
# when it is at least this sure AND gives the detector's label less
# than RELABEL_MAX_ORIGINAL probability.
RELABEL_MIN_CONFIDENCE = float(os.getenv("VISION_RELABEL_MIN", "0.5"))
RELABEL_MAX_ORIGINAL = 0.1

# Boxes the detector calls "person" contain whatever the person holds,
# so CLIP would name the held object instead; never rename these.
NEVER_RELABEL = {"person"}

# Ignore boxes covering almost the whole frame (usually background).
MAX_BOX_AREA = 0.85

# Text reading (OCR) is slow, so only read the most confident
# evidence objects in each frame.
OCR_MAX_OBJECTS = int(os.getenv("OCR_MAX_OBJECTS", "3"))

DISCLAIMER = (
    "Visual candidates only. Appearance cannot establish chemical, "
    "biological or ballistic identity; confirm by laboratory analysis "
    "and expert review."
)

_lock = threading.Lock()
_division_models = {}

# Ultralytics resolves weights/clip relative to the working directory,
# so load models from the project root.
_cwd = os.getcwd()
try:
    os.chdir(BASE_DIR)
    WEIGHTS_DIR.mkdir(exist_ok=True)

    _base_detector = YOLOWorld(str(MODEL_PATH))

    clip_model, clip_preprocess = clip.load(
        "ViT-B/32",
        device="cpu",
        download_root=str(WEIGHTS_DIR / "clip")
    )
    clip_model.eval()
finally:
    os.chdir(_cwd)


def _get_division_model(division: str):
    """Detector + CLIP text features for a division (built once, cached)."""
    if division in _division_models:
        return _division_models[division]

    classes = division_classes(division)
    labels = list(classes)
    descriptions = [classes[label] for label in labels]

    cwd = os.getcwd()
    try:
        os.chdir(BASE_DIR)
        detector = copy.deepcopy(_base_detector)
        detector.set_classes(descriptions)
    finally:
        os.chdir(cwd)

    with torch.no_grad():
        text = clip_model.encode_text(
            clip.tokenize([f"a photo of a {d}" for d in descriptions])
        )
        text_features = text / text.norm(dim=-1, keepdim=True)

    _division_models[division] = (detector, labels, classes, text_features)
    return _division_models[division]


def warm_up(divisions=None):
    """Build division models ahead of time so first frames are fast."""
    with _lock:
        for division in divisions or DIVISIONS:
            _get_division_model(division)


def _clip_scores(frame, boxes, text_features):
    """Return a CLIP probability vector over labels for each box crop."""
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
        logits = 100.0 * image_features @ text_features.T

    return logits.softmax(dim=-1)


def _summarize(detections, classes, division):
    """Group detections into evidence items and context objects."""
    groups = defaultdict(list)
    for d in detections:
        groups[d["label"]].append(d["confidence"])

    evidence, context = [], []
    for label, confs in groups.items():
        item = {
            "label": label,
            "description": classes[label],
            "count": len(confs),
            "max_confidence": round(max(confs), 3),
        }
        is_evidence = is_evidence_label(division, label)
        (evidence if is_evidence else context).append(item)

    evidence.sort(key=lambda i: i["max_confidence"], reverse=True)
    context.sort(key=lambda i: i["max_confidence"], reverse=True)
    return evidence, context


def build_sentence(division_name, evidence, context):
    """Plain-language observation for a downstream AI system."""
    if evidence:
        items = ", ".join(
            f"{i['count']} x {i['label']} "
            f"({round(i['max_confidence'] * 100)}% confidence)"
            for i in evidence
        )
        sentence = (
            f"{division_name} visual scan: observed possible "
            f"evidence items: {items}."
        )
    else:
        sentence = (
            f"{division_name} visual scan: no evidence items "
            f"were recognized."
        )

    if context:
        sentence += " Also visible: " + ", ".join(
            i["label"] for i in context
        ) + "."

    return sentence + " " + DISCLAIMER


def _read_texts(frame, detections, evidence):
    """Run OCR on the top evidence objects and attach what was read."""
    targets = [d for d in detections if d["is_evidence"]][:OCR_MAX_OBJECTS]

    for detection in detections:
        if detection["is_evidence"]:
            detection["text_found"] = None

    for detection in targets:
        detection["text_found"] = read_object_text(frame, detection["box"])

    # Give each evidence summary the text of its best-read detection.
    for item in evidence:
        item["text_found"] = next(
            (
                d["text_found"] for d in detections
                if d["label"] == item["label"] and d.get("text_found")
            ),
            None,
        )


def _text_sentence(evidence):
    parts = []
    for item in evidence:
        text = item.get("text_found")
        if not text:
            continue
        fields = {k: v for k, v in text["fields"].items() if v}
        summary = ", ".join(
            f"{k.replace('_', ' ')}: {v}" for k, v in fields.items()
        ) or text["raw_text"].replace("\n", " ")[:120]
        parts.append(f"{item['label']} ({summary})")

    if not parts:
        return ""
    return " Text read on items: " + "; ".join(parts) + "."


def analyze_frame(
    image_bytes: bytes,
    division: str = DEFAULT_DIVISION,
    read_text: bool = False,
):
    if division not in DIVISIONS:
        raise ValueError(f"Unsupported division: {division}")

    data = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(data, cv2.IMREAD_COLOR)

    if frame is None:
        raise ValueError("Invalid camera image")

    height, width = frame.shape[:2]

    if max(height, width) > 1920:
        raise ValueError("Image dimensions too large")

    # Models are shared across requests; process one frame at a time.
    with _lock:
        detector, labels, classes, text_features = (
            _get_division_model(division)
        )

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
            _clip_scores(
                frame, [c[0] for c in candidates], text_features
            )
            if candidates else []
        )

    detections = []

    for (box, cls, conf), probs in zip(candidates, scores):
        label = labels[cls]
        detector_label = label
        best = int(probs.argmax())
        best_prob = float(probs[best])

        if (
            label not in NEVER_RELABEL
            and best != cls
            and best_prob >= RELABEL_MIN_CONFIDENCE
            and float(probs[cls]) < RELABEL_MAX_ORIGINAL
        ):
            label = labels[best]
            conf = best_prob

        detections.append({
            "label": label,
            "confidence": round(conf, 3),
            "box": box,
            "is_evidence": is_evidence_label(division, label),
            "detector_label": detector_label,
            "verified_by_clip": label == labels[best],
        })

    detections.sort(key=lambda d: d["confidence"], reverse=True)

    division_name = DIVISIONS[division]["name"]
    evidence, context = _summarize(detections, classes, division)

    sentence = build_sentence(division_name, evidence, context)
    if read_text:
        _read_texts(frame, detections, evidence)
        # Keep the disclaimer as the last sentence.
        sentence = sentence.replace(
            " " + DISCLAIMER, _text_sentence(evidence) + " " + DISCLAIMER
        )

    return {
        "division": division,
        "division_name": division_name,
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "width": width,
        "height": height,
        "count": len(detections),
        "detections": detections,
        "evidence": evidence,
        "context_objects": context,
        "sentence": sentence,
        "text_read": read_text,
        "requires_expert_review": True,
    }
