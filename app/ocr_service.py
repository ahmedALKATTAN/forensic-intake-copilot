"""Read printed text on detected objects (medicine boxes, bottles, bags...).

Uses EasyOCR locally, so evidence images never leave this machine.
The raw text is then searched for useful fields such as strength,
lot number and expiry date.
"""
import os
import re
import threading
from pathlib import Path

import cv2
from bidi.algorithm import get_display

BASE_DIR = Path(__file__).resolve().parent.parent
OCR_MODEL_DIR = BASE_DIR / "weights" / "easyocr"

# EasyOCR cannot mix Arabic with Turkish in one reader, so use two:
# a Latin-script reader (English + Turkish) and an Arabic reader.
READER_LANGUAGES = [
    ["en", "tr"],
    ["ar", "en"],
]

# Ignore text pieces the OCR is less sure about than this (0-1).
MIN_TEXT_CONFIDENCE = float(os.getenv("OCR_MIN_CONFIDENCE", "0.3"))

# Crops smaller than this (pixels) are too small to contain readable text.
MIN_CROP_SIDE = 32

# Small crops are enlarged so small print becomes readable.
TARGET_CROP_SIDE = 640
MAX_CROP_SIDE = 1280

_lock = threading.Lock()
_readers = None


def _get_readers():
    global _readers
    if _readers is None:
        import easyocr  # imported lazily: slow to load

        OCR_MODEL_DIR.mkdir(parents=True, exist_ok=True)
        _readers = [
            easyocr.Reader(
                languages,
                gpu=False,
                model_storage_directory=str(OCR_MODEL_DIR),
                verbose=False,
            )
            for languages in READER_LANGUAGES
        ]
    return _readers


def warm_up():
    """Load (and on first run download) the OCR models."""
    with _lock:
        _get_readers()


# ---------------------------------------------------------------------
# Image preparation
# ---------------------------------------------------------------------

def _crop(frame, box):
    height, width = frame.shape[:2]
    x1, y1, x2, y2 = box

    # Keep a margin so text at the box edge is not cut off.
    pad_x = int((x2 - x1) * 0.08)
    pad_y = int((y2 - y1) * 0.08)
    crop = frame[
        max(0, y1 - pad_y):min(height, y2 + pad_y),
        max(0, x1 - pad_x):min(width, x2 + pad_x),
    ]

    if min(crop.shape[:2]) < MIN_CROP_SIDE:
        return None

    longest = max(crop.shape[:2])
    scale = 1.0
    if longest < TARGET_CROP_SIDE:
        scale = TARGET_CROP_SIDE / longest
    elif longest > MAX_CROP_SIDE:
        scale = MAX_CROP_SIDE / longest

    if scale != 1.0:
        crop = cv2.resize(
            crop, None, fx=scale, fy=scale,
            interpolation=cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA,
        )
    return crop


def _read(crop):
    """Run every reader and keep the one that read the most text."""
    best = []
    best_score = 0.0

    for reader in _get_readers():
        pieces = [
            (bbox, text.strip(), float(conf))
            for bbox, text, conf in reader.readtext(crop)
            if conf >= MIN_TEXT_CONFIDENCE and text.strip()
        ]
        score = sum(len(text) * conf for _, text, conf in pieces)
        if score > best_score:
            best, best_score = pieces, score

    return best


def _to_lines(pieces):
    """Order text pieces top-to-bottom, left-to-right, grouped into lines."""
    items = []
    for bbox, text, conf in pieces:
        if ARABIC.search(text):
            text = get_display(text)
        ys = [p[1] for p in bbox]
        xs = [p[0] for p in bbox]
        items.append({
            "text": text,
            "conf": conf,
            "top": min(ys),
            "left": min(xs),
            "height": max(ys) - min(ys),
        })

    items.sort(key=lambda i: (i["top"], i["left"]))

    lines = []
    for item in items:
        if lines and abs(item["top"] - lines[-1][0]["top"]) < (
            0.5 * max(item["height"], lines[-1][0]["height"])
        ):
            lines[-1].append(item)
        else:
            lines.append([item])

    result = []
    for line in lines:
        # Arabic lines read right-to-left.
        rtl = any(ARABIC.search(i["text"]) for i in line)
        line.sort(key=lambda i: i["left"], reverse=rtl)
        result.append({
            "text": " ".join(i["text"] for i in line),
            "height": max(i["height"] for i in line),
            "conf": sum(i["conf"] for i in line) / len(line),
        })
    return result


# ---------------------------------------------------------------------
# Field extraction
# ---------------------------------------------------------------------

_DATE = (
    r"(\d{1,2}[./\-]\d{1,2}[./\-]\d{2,4}"
    r"|\d{4}[./\-]\d{1,2}(?:[./\-]\d{1,2})?"
    r"|\d{1,2}[./\-]\d{2,4})"
)

PATTERNS = {
    "strength": re.compile(
        r"\b\d+(?:[.,]\d+)?\s?"
        r"(?:mg|mcg|µg|μg|g|ml|mL|IU|iu|%|ملغ|مغ|مل|غ)"
        r"(?:\s?/\s?\d*(?:[.,]\d+)?\s?(?:ml|mL|g|tablet|doz))?\b",
        re.IGNORECASE,
    ),
    "quantity": re.compile(
        r"\b\d+\s?(?:x\s?)?"
        r"(?:film[\s\-]?(?:coated\s)?tablets?|tablets?|tabs?|capsules?|caps?"
        r"|kaps[uü]l|ampoules?|ampul|sachets?|sa[sş]e|dragees?|draje"
        r"|vials?|flakon|pieces?|adet|أقراص|قرص|كبسولة|كبسولات|أمبولة)"
        r"(?!\w)",
        re.IGNORECASE,
    ),
    "lot_number": re.compile(
        r"(?:\bLOT|\bBatch|\bCh\.?\s?-?B\.?|\bSeri\s?No|\bParti\s?No"
        r"|\bB\.?\s?No|رقم التشغيلة|التشغيلة|رقم الدفعة)"
        r"\s*[:.#]?\s*([A-Z0-9][A-Z0-9\-/]{2,})",
        re.IGNORECASE,
    ),
    "expiry_date": re.compile(
        r"(?:\bEXP(?:IRY)?|\bSKT|\bS\.K\.T|\bSon\s?Kul\w*|\bUse\s?by"
        r"|\bBest\s?before|تاريخ الانتهاء|ينتهي في|انتهاء)"
        r"\.?\s*(?:date)?\s*[:.]?\s*" + _DATE,
        re.IGNORECASE,
    ),
    "manufacture_date": re.compile(
        r"(?:\bMFG|\bMFD|\bManufactured|\bÜ\.?T\.?|\bÜretim\w*"
        r"|تاريخ الإنتاج|تاريخ الانتاج|الإنتاج)"
        r"\.?\s*(?:date)?\s*[:.]?\s*" + _DATE,
        re.IGNORECASE,
    ),
    "barcode_number": re.compile(r"(?<!\d)(\d{8}|\d{12,14})(?!\d)"),
}

MANUFACTURER_HINTS = re.compile(
    r"\b(?:Ltd|Limited|A\.?\s?Ş|San\.|Tic\.|Inc|GmbH|S\.?A\.?|AG|Pharma\w*"
    r"|İlaç|Ilac|Laborator\w*|Healthcare|Pharmaceuticals?)\b",
    re.IGNORECASE,
)

ARABIC = re.compile(r"[؀-ۿ]")
TURKISH = re.compile(r"[ğĞşŞıİçÇöÖüÜ]")


def _first(pattern, text, group=0):
    match = pattern.search(text)
    return match.group(group).strip() if match else None


def _product_name(lines, used):
    """Guess the product name: the largest printed line that is mostly
    letters and is not already one of the other fields."""
    candidates = [
        line for line in lines
        if sum(c.isalpha() for c in line["text"]) >= 3
        and not any(u and u in line["text"] for u in used)
        and not MANUFACTURER_HINTS.search(line["text"])
    ]
    if not candidates:
        return None
    best = max(candidates, key=lambda l: l["height"])
    return best["text"]


ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def extract_fields(lines):
    text = "\n".join(line["text"] for line in lines).translate(ARABIC_DIGITS)

    fields = {
        "strength": _first(PATTERNS["strength"], text),
        "quantity": _first(PATTERNS["quantity"], text),
        "lot_number": _first(PATTERNS["lot_number"], text, 1),
        "expiry_date": _first(PATTERNS["expiry_date"], text, 1),
        "manufacture_date": _first(PATTERNS["manufacture_date"], text, 1),
        "barcode_number": _first(PATTERNS["barcode_number"], text, 1),
    }

    manufacturer = next(
        (l["text"] for l in lines if MANUFACTURER_HINTS.search(l["text"])),
        None,
    )
    fields["manufacturer"] = manufacturer
    fields["product_name"] = _product_name(
        lines, [v for v in fields.values() if v]
    )

    # Put product name first for readability.
    return {"product_name": fields.pop("product_name"), **fields}


def _language(text):
    if ARABIC.search(text):
        return "ar"
    if TURKISH.search(text):
        return "tr"
    return "en"


# ---------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------

def read_object_text(frame, box):
    """Read the text on one detected object.

    Returns None when nothing readable was found.
    """
    crop = _crop(frame, box)
    if crop is None:
        return None

    with _lock:
        pieces = _read(crop)

    if not pieces:
        return None

    lines = _to_lines(pieces)
    raw_text = "\n".join(line["text"] for line in lines)

    return {
        "raw_text": raw_text,
        "lines": [line["text"] for line in lines],
        "language": _language(raw_text),
        "fields": extract_fields(lines),
        "ocr_confidence": round(
            sum(c for _, _, c in pieces) / len(pieces), 3
        ),
        "requires_expert_review": True,
    }
