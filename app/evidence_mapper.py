
# app/evidence_mapper.py

from datetime import datetime, timezone

# Demo mapping only.
# Replace these labels with official CLIMS class/type IDs.
#   vision label -> (evidence class, evidence type)
_CLASS_GROUPS = {
    "Biological Evidence": {
        "swab": "Swab",
        "swab tube": "Swab Tube",
        "sexual assault kit": "Sexual Assault Kit",
        "blood tube": "Blood Tube",
        "blood stain": "Blood Stain",
        "blood drop": "Blood Drop",
        "bloodstained cloth": "Bloodstained Cloth",
        "urine container": "Urine Sample",
        "hair": "Hair",
        "fingernail clipping": "Fingernail Clipping",
        "cigarette butt": "Cigarette Butt",
        "chewing gum": "Chewing Gum",
        "toothbrush": "Toothbrush",
        "condom": "Condom",
        "tissue": "Tissue",
        "razor": "Razor",
    },
    "Chemical Evidence": {
        "tablet": "Tablet",
        "pill": "Tablet",
        "capsule": "Capsule",
        "ampoule": "Ampoule",
        "vial": "Vial",
        "blister pack": "Blister Pack",
        "medicine box": "Medicine Box",
        "pill bottle": "Pill Bottle",
        "medicine bottle": "Medicine Bottle",
        "dropper bottle": "Dropper Bottle",
        "insulin pen": "Insulin Pen",
        "syringe": "Syringe",
        "needle": "Needle",
        "powder": "Powder",
        "pressed block": "Pressed Block",
        "plant material": "Plant Material",
        "zip bag": "Zip Bag",
        "rolled paper": "Rolled Paper",
        "cigarette": "Cigarette",
        "glass pipe": "Glass Pipe",
        "pipe": "Smoking Pipe",
        "vape pen": "Vape Pen",
        "aluminium foil": "Aluminium Foil",
        "alcohol bottle": "Alcohol Bottle",
        "reagent bottle": "Reagent Bottle",
        "acid bottle": "Chemical Bottle",
        "chemical drum": "Chemical Drum",
        "beaker": "Beaker",
        "flask": "Flask",
        "test tube": "Test Tube",
        "pipette": "Pipette",
        "liquid container": "Liquid Container",
        "sample cup": "Sample Cup",
    },
    "Injury Documentation": {
        "wound": "Wound",
        "bruise": "Bruise",
        "bite mark": "Bite Mark",
    },
    "Digital Evidence": {
        "mobile phone": "Mobile Phone",
        "phone": "Mobile Phone",
        "cell phone": "Mobile Phone",
        "laptop": "Laptop",
        "tablet computer": "Tablet Computer",
        "desktop computer": "Desktop Computer",
        "monitor": "Monitor",
        "keyboard": "Keyboard",
        "hard drive": "Hard Drive",
        "external hard drive": "External Hard Drive",
        "usb flash drive": "USB Flash Drive",
        "memory card": "Memory Card",
        "sim card": "SIM Card",
        "smartwatch": "Smartwatch",
        "digital camera": "Digital Camera",
        "cctv recorder": "CCTV Recorder",
        "router": "Router",
        "game console": "Game Console",
        "charger cable": "Charger Cable",
        "card skimmer": "Card Skimmer",
    },
    "Financial Evidence": {
        "banknote": "Banknote",
        "cash bundle": "Cash Bundle",
        "coin": "Coin",
        "wallet": "Wallet",
        "credit card": "Credit Card",
        "check": "Bank Check",
    },
    "Identity Document": {
        "id card": "ID Card",
        "driver license": "Driver License",
        "passport": "Passport",
    },
    "Document Evidence": {
        "document": "Document",
        "paper": "Paper",
        "handwritten note": "Handwritten Note",
        "signature": "Signature",
        "notebook": "Notebook",
        "receipt": "Receipt",
        "contract": "Contract",
        "business card": "Business Card",
        "stamp": "Stamp Impression",
        "rubber stamp": "Rubber Stamp",
        "envelope": "Envelope",
        "pen": "Pen",
        "pencil": "Pencil",
        "marker": "Marker",
        "printer": "Printer",
    },
    "Firearms Evidence": {
        "handgun": "Handgun",
        "revolver": "Revolver",
        "rifle": "Rifle",
        "shotgun": "Shotgun",
        "cartridge case": "Cartridge Case",
        "bullet": "Bullet",
        "pellet": "Pellet",
        "ammunition box": "Ammunition Box",
        "magazine": "Magazine",
        "shotgun shell": "Shotgun Shell",
        "suppressor": "Suppressor",
        "holster": "Holster",
        "gsr kit": "GSR Kit",
    },
    "Fire Debris": {
        "burnt debris": "Burnt Debris",
        "charred wood": "Charred Wood",
        "burnt paper": "Burnt Paper",
        "burnt clothing": "Burnt Clothing",
        "ash": "Ash",
        "fuel container": "Fuel Container",
        "jerrycan": "Jerrycan",
        "gas cylinder": "Gas Cylinder",
        "molotov bottle": "Molotov Bottle",
        "matches": "Matches",
        "candle": "Candle",
        "fireworks": "Fireworks",
        "rag": "Rag",
        "electrical wire": "Electrical Wire",
        "metal can": "Metal Can",
        "spray can": "Spray Can",
    },
    "Physical Evidence": {
        "eyeglasses": "Eyeglasses",
        "sunglasses": "Sunglasses",
        "knife": "Knife",
        "scalpel": "Scalpel",
        "ligature": "Ligature",
        "lighter": "Lighter",
        "keys": "Keys",
        "watch": "Watch",
        "jewelry": "Jewelry",
        "handbag": "Handbag",
        "backpack": "Backpack",
        "clothing": "Clothing",
        "underwear": "Underwear",
        "shoe": "Shoe",
        "glove": "Glove",
        "hat": "Hat",
        "face mask": "Face Mask",
        "bed sheet": "Bed Sheet",
        "body bag": "Body Bag",
        "glass bottle": "Glass Bottle",
        "drinking bottle": "Drinking Bottle",
        "drink can": "Drink Can",
        "cup": "Cup",
        "scale": "Weighing Scale",
        "spoon": "Spoon",
    },
    "Packaging": {
        "plastic bag": "Plastic Bag",
        "evidence bag": "Evidence Bag",
        "sealed package": "Sealed Package",
        "paper envelope": "Paper Envelope",
        "evidence can": "Evidence Can",
        "nylon bag": "Nylon Bag",
    },
}

EVIDENCE_MAPPING = {
    label: (evidence_class, evidence_type)
    for evidence_class, labels in _CLASS_GROUPS.items()
    for label, evidence_type in labels.items()
}

# Mapped even when the division treats them as context (e.g. a phone seen
# while scanning drugs is still worth recording).
ALWAYS_MAP = {"phone", "mobile phone", "cell phone", "laptop"}

# Scene tools (rulers, numbered markers) are recognized but never reported
# as evidence: "ruler", "evidence marker".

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
    "Powder": "Possible powder observed. Substance unidentified.",
    "Pressed Block": "Possible pressed block observed. Substance unidentified.",
    "Plant Material": "Possible plant material observed. Substance unidentified.",
    "Blood Stain": "Possible blood-like stain. Not confirmed as blood.",
    "Blood Drop": "Possible blood-like drop. Not confirmed as blood.",
    "Bloodstained Cloth": "Cloth with possible blood-like stains. Not confirmed.",
    "Swab": "Possible swab observed. Body site must be recorded separately.",
    "Banknote": "Possible banknote observed. Authenticity unverified.",
    "Cash Bundle": "Possible bundle of banknotes. Amount and authenticity unverified.",
    "Credit Card": "Possible payment card observed.",
    "ID Card": "Possible identity card observed. Authenticity unverified.",
    "Passport": "Possible passport observed. Authenticity unverified.",
    "Driver License": "Possible driver license observed. Authenticity unverified.",
    "Handgun": "Possible handgun observed. Handle as a loaded firearm.",
    "Revolver": "Possible revolver observed. Handle as a loaded firearm.",
    "Rifle": "Possible rifle observed. Handle as a loaded firearm.",
    "Shotgun": "Possible shotgun observed. Handle as a loaded firearm.",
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

        if not detection.get("is_evidence", True) and label not in ALWAYS_MAP:
            continue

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
                    f"Possible {evidence_type.lower()} observed."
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
