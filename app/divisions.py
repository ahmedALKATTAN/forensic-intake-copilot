"""Forensic division vocabularies for the vision system.

Each division maps a display label -> description. The label is what users
and downstream systems see; the description is the plain-language prompt
the AI models search for. Edit these lists to match your lab's evidence.

Tips for tuning:
- Describe what the object LOOKS like ("small red-brown stain", "plastic
  card with chip"), not what it is legally. The AI only sees the picture.
- Keep each division focused (about 15-40 labels). Too many similar labels
  make the AI less sure about all of them.
- Things that look identical cannot be told apart by a camera, e.g. an
  anal swab and a buccal swab are both "swab". Record the body site by
  voice or from the label text (OCR) instead.

COMMON_OBJECTS are included in every division so that hands, faces, phones
etc. are recognized as what they are instead of being forced into an
evidence label. They are reported as "context", not evidence, UNLESS the
division lists the same label as evidence (e.g. "laptop" in Digital
Forensics), in which case it counts as evidence there.
"""

COMMON_OBJECTS = {
    "person": "person",
    "hand": "human hand",
    "face": "human face",
    "phone": "smartphone",
    "laptop": "laptop computer",
    "keyboard": "computer keyboard",
    "pen": "pen",
    "cup": "drinking cup",
    "table": "table",
    "chair": "chair",
}

# Shared evidence vocabularies reused by several divisions.
_PACKAGING = {
    "sealed package": "sealed evidence package",
    "evidence bag": "transparent plastic evidence bag with label",
    "paper envelope": "brown paper evidence envelope",
}

_MONEY_AND_CARDS = {
    "banknote": "paper banknote money",
    "cash bundle": "bundle of banknotes",
    "coin": "metal coin",
    "wallet": "leather wallet",
    "credit card": "plastic bank credit card with chip",
    "business card": "small printed business card",
    "id card": "identity card with photo",
    "driver license": "driver license card with photo",
    "passport": "passport booklet",
}

_SWABS_AND_SAMPLES = {
    "swab": "cotton swab on a stick",
    "swab tube": "swab collection tube",
    "sexual assault kit": "sexual assault evidence collection kit box",
    "blood tube": "blood collection tube with colored cap",
    "blood stain": "red-brown blood stain",
    "blood drop": "small drop of blood",
    "bloodstained cloth": "cloth with blood stains",
    "urine container": "urine sample container",
}

_DIGITAL = {
    "phone": "mobile smartphone",
    "laptop": "laptop computer",
    "tablet computer": "tablet computer like an iPad",
    "desktop computer": "desktop computer tower",
    "monitor": "computer monitor screen",
    "hard drive": "computer hard disk drive",
    "external hard drive": "portable external hard drive",
    "usb flash drive": "usb flash drive memory stick",
    "memory card": "small sd memory card",
    "sim card": "mobile phone sim card",
    "smartwatch": "smartwatch on a wrist band",
    "digital camera": "digital photo camera",
    "cctv recorder": "cctv dvr video recorder box",
    "router": "wifi internet router",
    "game console": "video game console",
    "charger cable": "phone charger cable",
}


DIVISIONS = {
    "drug_chemistry": {
        "name": "Drug Chemistry",
        "classes": {
            "blister pack": "blister pack of pills",
            "pill": "single pill or tablet",
            "capsule": "medicine capsule",
            "pill bottle": "pill bottle",
            "medicine box": "medicine box packaging",
            "plastic bag": "small plastic bag",
            "zip bag": "small zip lock bag with powder",
            "powder": "white powder",
            "pressed block": "pressed brick block of drugs wrapped in tape",
            "plant material": "dried plant material",
            "rolled paper": "rolled cigarette paper",
            "cigarette": "cigarette",
            "aluminium foil": "piece of aluminium foil",
            "glass pipe": "glass smoking pipe",
            "pipe": "smoking pipe",
            "vape pen": "electronic vape pen",
            "dropper bottle": "small dropper bottle",
            "scale": "digital weighing scale",
            "syringe": "syringe",
            "spoon": "spoon",
            "lighter": "cigarette lighter",
            "banknote": "paper banknote money",
            "cash bundle": "bundle of banknotes",
            **_PACKAGING,
        },
    },
    "toxicology": {
        "name": "Toxicology",
        "classes": {
            "blood tube": "blood collection tube with colored cap",
            "urine container": "urine sample container",
            "vial": "small glass vial",
            "syringe": "syringe",
            "needle": "hypodermic needle",
            "insulin pen": "insulin injection pen",
            "medicine bottle": "medicine bottle",
            "medicine box": "medicine box packaging",
            "pill bottle": "pill bottle",
            "blister pack": "blister pack of pills",
            "pill": "single pill or tablet",
            "capsule": "medicine capsule",
            "dropper bottle": "small dropper bottle",
            "ampoule": "small sealed glass medicine ampoule",
            "alcohol bottle": "bottle of alcohol drink",
            "glass bottle": "glass bottle",
            "drink can": "drink can",
            "sample cup": "plastic sample cup",
            "cup": "drinking cup with liquid",
            **_PACKAGING,
        },
    },
    "forensic_medicine": {
        "name": "Forensic Medicine",
        "classes": {
            **_SWABS_AND_SAMPLES,
            "wound": "skin wound",
            "bruise": "bruise on skin",
            "bite mark": "bite mark on skin",
            "ligature": "rope or cord ligature",
            "clothing": "piece of clothing",
            "underwear": "underwear",
            "shoe": "shoe",
            "glove": "latex glove",
            "body bag": "body bag",
            "scalpel": "scalpel",
            "knife": "knife",
            "ruler": "forensic scale ruler",
            "hair": "strand of hair",
            "fingernail clipping": "fingernail clipping",
            "id card": "identity card with photo",
            **_PACKAGING,
        },
    },
    "chemistry": {
        "name": "Chemistry",
        "classes": {
            "glass bottle": "glass bottle",
            "reagent bottle": "laboratory reagent bottle",
            "acid bottle": "chemical bottle with hazard label",
            "beaker": "laboratory beaker",
            "flask": "laboratory flask",
            "test tube": "test tube",
            "vial": "small glass vial",
            "jerrycan": "plastic jerrycan",
            "chemical drum": "large chemical drum barrel",
            "gas cylinder": "compressed gas cylinder",
            "spray can": "aerosol spray can",
            "powder": "white powder",
            "liquid container": "plastic liquid container",
            "pipette": "laboratory pipette",
            "syringe": "syringe",
            "glove": "latex glove",
            **_PACKAGING,
        },
    },
    "dna": {
        "name": "DNA / Biology",
        "classes": {
            **_SWABS_AND_SAMPLES,
            "toothbrush": "toothbrush",
            "hair": "strand of hair",
            "cigarette butt": "cigarette butt",
            "chewing gum": "piece of chewing gum",
            "drinking bottle": "drinking bottle",
            "cup": "used drinking cup",
            "condom": "used condom",
            "tissue": "used paper tissue",
            "razor": "shaving razor",
            "hat": "hat or cap",
            "face mask": "face mask",
            "clothing": "piece of clothing",
            "underwear": "underwear",
            "bed sheet": "bed sheet",
            "glove": "latex glove",
            "fingernail clipping": "fingernail clipping",
            **_PACKAGING,
        },
    },
    "fire_debris": {
        "name": "Fire Debris / Arson",
        "classes": {
            "burnt debris": "burnt debris",
            "charred wood": "charred wood",
            "burnt paper": "burnt paper",
            "burnt clothing": "burnt piece of clothing",
            "ash": "pile of ash",
            "fuel container": "fuel container",
            "jerrycan": "plastic jerrycan",
            "gas cylinder": "gas cylinder",
            "glass bottle": "glass bottle",
            "molotov bottle": "glass bottle with cloth wick",
            "lighter": "cigarette lighter",
            "matches": "box of matches",
            "candle": "candle",
            "fireworks": "fireworks",
            "rag": "cloth rag",
            "electrical wire": "melted electrical wire",
            "metal can": "metal paint can",
            "spray can": "aerosol spray can",
            "evidence can": "sealed metal evidence can",
            "nylon bag": "nylon fire debris bag",
        },
    },
    "documents": {
        "name": "Questioned Documents",
        "classes": {
            "document": "printed paper document",
            "paper": "blank sheet of paper",
            "handwritten note": "handwritten note",
            "signature": "handwritten signature",
            "notebook": "notebook",
            "receipt": "printed shop receipt",
            "check": "bank check",
            "contract": "multi-page contract",
            **_MONEY_AND_CARDS,
            "stamp": "rubber stamp impression",
            "rubber stamp": "rubber stamp tool",
            "envelope": "paper envelope",
            "pen": "pen",
            "pencil": "pencil",
            "marker": "marker pen",
            "printer": "printer",
        },
    },
    "digital_forensics": {
        "name": "Digital Forensics",
        "classes": {
            **_DIGITAL,
            "keyboard": "computer keyboard",
            "credit card": "plastic bank credit card with chip",
            "card skimmer": "card skimming device",
            **_PACKAGING,
        },
    },
    "ballistics": {
        "name": "Firearms / Ballistics",
        "classes": {
            "handgun": "handgun",
            "revolver": "revolver",
            "rifle": "rifle",
            "shotgun": "shotgun",
            "cartridge case": "spent cartridge case",
            "bullet": "bullet",
            "pellet": "shotgun pellet",
            "ammunition box": "box of ammunition",
            "magazine": "firearm magazine",
            "shotgun shell": "shotgun shell",
            "suppressor": "firearm suppressor silencer",
            "holster": "gun holster",
            "gsr kit": "gunshot residue collection kit",
            "knife": "knife",
            "evidence marker": "numbered evidence marker",
            **_PACKAGING,
        },
    },

    "evidence_intake": {
        "name": "General Evidence Intake",
        "classes": {
            # Digital
            "phone": "mobile smartphone",
            "laptop": "laptop computer",
            "tablet computer": "tablet computer like an iPad",
            "usb flash drive": "usb flash drive memory stick",
            "hard drive": "computer hard disk drive",
            "memory card": "small sd memory card",
            "sim card": "mobile phone sim card",
            "smartwatch": "smartwatch on a wrist band",
            # Money, cards, identity
            **_MONEY_AND_CARDS,
            # Documents and writing
            "document": "printed paper document",
            "paper": "sheet of paper",
            "notebook": "notebook",
            "pen": "pen",
            "pencil": "pencil",
            # Personal items
            "keys": "set of keys",
            "watch": "wrist watch",
            "jewelry": "ring or necklace jewelry",
            "eyeglasses": "pair of eyeglasses spectacles",
            "sunglasses": "pair of sunglasses",
            "handbag": "handbag",
            "backpack": "backpack",
            "clothing": "piece of clothing",
            "shoe": "shoe",
            # Drugs and medicine
            "tablet": "single pharmaceutical pill tablet",
            "capsule": "pharmaceutical medicine capsule",
            "ampoule": "small sealed glass medicine ampoule",
            "vial": "small medicine glass vial",
            "blister pack": "blister pack containing tablets",
            "medicine box": "medicine box packaging",
            "syringe": "syringe",
            # Biological
            "swab": "cotton swab on a stick",
            "blood tube": "blood collection tube with colored cap",
            "blood stain": "red-brown blood stain",
            "cigarette butt": "cigarette butt",
            # Weapons and tools
            "knife": "knife",
            "handgun": "handgun",
            "lighter": "cigarette lighter",
            # Packaging
            "plastic bag": "small plastic bag",
            **_PACKAGING,
        },
    },

}

DEFAULT_DIVISION = "drug_chemistry"


def division_classes(division_id: str) -> dict:
    """Evidence classes + common objects for a division.

    A label the division lists as evidence keeps its evidence description;
    common objects are only added for labels the division does not use.
    """
    if division_id not in DIVISIONS:
        raise ValueError(f"Unsupported division: {division_id}")

    classes = dict(DIVISIONS[division_id]["classes"])
    for label, description in COMMON_OBJECTS.items():
        classes.setdefault(label, description)
    return classes


def is_evidence_label(division_id: str, label: str) -> bool:
    """True when the label is evidence in this division (not context)."""
    return label in DIVISIONS[division_id]["classes"]
