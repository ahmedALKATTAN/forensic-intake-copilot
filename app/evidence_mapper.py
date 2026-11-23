
# app/evidence_mapper.py

from datetime import datetime, timezone

# Demo mapping only.
# Replace these labels with official CLIMS class/type IDs.
EVIDENCE_MAPPING = {
    "mobile phone": ("Digital Evidence", "Mobile Phone"),
    "phone": ("Digital Evidence", "Mobile Phone"),
    "cell phone": ("Digital Evidence", "Mobile Phone"),
    "eyeglasses": ("Physical Evidence", "Eyeglasses"),
    "sunglasses": ("Physical Evidence", "Sunglasses"),
    "tablet": ("Chemical Evidence", "Tablet"),
    "pill": ("Chemical Evidence", "Tablet"),
    "capsule": ("Chemical Evidence", "Capsule"),
    "ampoule": ("Chemical Evidence", "Ampoule"),
    "vial": ("Chemical Evidence", "Vial"),
    "blister pack": ("Chemical Evidence", "Blister Pack"),
    "medicine box": ("Chemical Evidence", "Medicine Box"),
    "pill bottle": ("Chemical Evidence", "Pill Bottle"),
    "medicine bottle": ("Chemical Evidence", "Medicine Bottle"),
    "plastic bag": ("Packaging", "Plastic Bag"),
    "sealed package": ("Packaging", "Sealed Package"),
}

DESCRIPTION_TEMPLATES = {
    "Mobile Phone": "Possible mobile phone observed.",
    "Eyeglasses": "Possible pair of eyeglasses observed.",
    "Sunglasses": "Possible pair of sunglasses observed.",
    "Tablet": "Possible tablet-shaped object. Substance unidentified.",
    "Capsule": "Possible capsule-shaped object. Substance unidentified.",
    "Ampoule": "Possible ampoule. Contents unverified.",
    "Vial": "Possible vial. Contents unverified.",
    "Blister Pack": "Possible blister pack observed.",
    "Medicine Box": "Possible medicine box observed. Contents unverified.",
    "Pill Bottle": "Possible pill bottle observed. Contents unverified.",
    "Medicine Bottle": "Possible medicine bottle observed. Contents unverified.",
    "Plastic Bag": "Possible plastic bag observed.",
    "Sealed Package": "Possible evidence package observed.",
}


def build_evidence_preview(vision_result):
    groups = {}

    # Use individual detection boxes, not the overall summary,
    # so we can preserve locations and avoid losing phone
    # detections classified as context objects.
    for detection in vision_result.get("detections", []):
        label = detection["label"].strip().lower()

        mapped = EVIDENCE_MAPPING.get(label)
        if mapped is None:
            continue

        evidence_class, evidence_type = mapped
        key = (evidence_class, evidence_type)

        if key not in groups:
            groups[key] = {
                "evidence_class": evidence_class,
                "evidence_type": evidence_type,
                "quantity": 0,
                "description": DESCRIPTION_TEMPLATES.get(
                    evidence_type,
                    "Possible evidence item observed."
                ),
                "confidence_scores": [],
                "bounding_boxes": [],
                "text_found": [],
                "requires_expert_review": True,
            }

        item = groups[key]
        item["quantity"] += 1
        item["confidence_scores"].append(
            float(detection["confidence"])
        )
        item["bounding_boxes"].append(detection["box"])
        if detection.get("text_found"):
            item["text_found"].append(detection["text_found"])

    evidences = []

    for item in groups.values():
        scores = item.pop("confidence_scores")

        item["detector_confidence_max"] = round(
            max(scores), 3
        )
        evidences.append(item)

    return {
        "source": "vision_ai",
        "action": "create_evidence_draft",
        "division": vision_result["division"],
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "status": "pending_expert_review",
        "total_evidence_types": len(evidences),
        "total_detected_items": sum(
            item["quantity"] for item in evidences
        ),
        "evidences": evidences,
        "requires_expert_review": True,
        "saved_to_clims": False,
        "warning": (
            "Visual identification and quantity are provisional. "
            "One item may be missed or detected more than once. "
            "Chemical identity cannot be determined from an image."
        ),
    }
