"""Forensic division vocabularies for the vision system.

Each division maps a display label -> description. The label is what users
and downstream systems see; the description is the plain-language prompt
the AI models search for. Edit these lists to match your lab's evidence.

COMMON_OBJECTS are included in every division so that hands, faces, phones
etc. are recognized as what they are instead of being forced into an
evidence label. They are reported separately as "context", not evidence.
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
            "powder": "white powder",
            "plant material": "dried plant material",
            "rolled paper": "rolled cigarette paper",
            "scale": "digital weighing scale",
            "syringe": "syringe",
            "spoon": "spoon",
            "lighter": "cigarette lighter",
            "pipe": "smoking pipe",
            "sealed package": "sealed evidence package",
        },
    },
    "toxicology": {
        "name": "Toxicology",
        "classes": {
            "blood tube": "blood collection tube",
            "urine container": "urine sample container",
            "vial": "small glass vial",
            "syringe": "syringe",
            "needle": "hypodermic needle",
            "medicine bottle": "medicine bottle",
            "blister pack": "blister pack of pills",
            "pill": "single pill or tablet",
            "capsule": "medicine capsule",
            "glass bottle": "glass bottle",
            "drink can": "drink can",
            "sample cup": "plastic sample cup",
            "sealed package": "sealed evidence package",
        },
    },
    "forensic_medicine": {
        "name": "Forensic Medicine",
        "classes": {
            "blood stain": "blood stain",
            "wound": "skin wound",
            "bruise": "bruise on skin",
            "clothing": "piece of clothing",
            "shoe": "shoe",
            "glove": "latex glove",
            "swab": "cotton swab",
            "body bag": "body bag",
            "scalpel": "scalpel",
            "ruler": "forensic scale ruler",
            "sealed package": "sealed evidence package",
        },
    },
    "chemistry": {
        "name": "Chemistry",
        "classes": {
            "glass bottle": "glass bottle",
            "reagent bottle": "laboratory reagent bottle",
            "beaker": "laboratory beaker",
            "flask": "laboratory flask",
            "test tube": "test tube",
            "vial": "small glass vial",
            "jerrycan": "plastic jerrycan",
            "spray can": "aerosol spray can",
            "powder": "white powder",
            "liquid container": "plastic liquid container",
            "pipette": "laboratory pipette",
            "sealed package": "sealed evidence package",
        },
    },
    "dna": {
        "name": "DNA / Biology",
        "classes": {
            "swab": "cotton swab",
            "swab tube": "swab collection tube",
            "blood stain": "blood stain",
            "toothbrush": "toothbrush",
            "hair": "strand of hair",
            "cigarette butt": "cigarette butt",
            "chewing gum": "piece of chewing gum",
            "drinking bottle": "drinking bottle",
            "clothing": "piece of clothing",
            "glove": "latex glove",
            "fingernail clipping": "fingernail clipping",
            "paper envelope": "paper envelope",
            "sealed package": "sealed evidence package",
        },
    },
    "fire_debris": {
        "name": "Fire Debris / Arson",
        "classes": {
            "burnt debris": "burnt debris",
            "charred wood": "charred wood",
            "ash": "pile of ash",
            "fuel container": "fuel container",
            "jerrycan": "plastic jerrycan",
            "glass bottle": "glass bottle",
            "lighter": "cigarette lighter",
            "matches": "box of matches",
            "rag": "cloth rag",
            "metal can": "metal paint can",
            "evidence can": "sealed metal evidence can",
            "nylon bag": "nylon fire debris bag",
        },
    },
    "documents": {
        "name": "Questioned Documents",
        "classes": {
            "document": "printed paper document",
            "handwritten note": "handwritten note",
            "signature": "handwritten signature",
            "check": "bank check",
            "passport": "passport",
            "id card": "identity card",
            "banknote": "banknote",
            "stamp": "rubber stamp impression",
            "envelope": "paper envelope",
            "contract": "multi-page contract",
            "printer": "printer",
        },
    },
    "ballistics": {
        "name": "Firearms / Ballistics",
        "classes": {
            "handgun": "handgun",
            "rifle": "rifle",
            "shotgun": "shotgun",
            "cartridge case": "spent cartridge case",
            "bullet": "bullet",
            "ammunition box": "box of ammunition",
            "magazine": "firearm magazine",
            "shotgun shell": "shotgun shell",
            "holster": "gun holster",
            "knife": "knife",
            "evidence marker": "numbered evidence marker",
            "sealed package": "sealed evidence package",
        },
    },

    "evidence_intake": {
        "name": "General Evidence Intake",
        "classes": {
            "mobile phone": "mobile smartphone",
            "eyeglasses": "pair of eyeglasses spectacles",
            "sunglasses": "pair of sunglasses",
            "tablet": "single pharmaceutical pill tablet",
            "capsule": "pharmaceutical medicine capsule",
            "ampoule": "small sealed glass medicine ampoule",
            "vial": "small medicine glass vial",
            "blister pack": "blister pack containing tablets",
            "plastic bag": "transparent plastic evidence bag",
            "sealed package": "sealed evidence package",
        },
    },

}

DEFAULT_DIVISION = "drug_chemistry"


def division_classes(division_id: str) -> dict:
    """Evidence classes + common objects for a division."""
    if division_id not in DIVISIONS:
        raise ValueError(f"Unsupported division: {division_id}")

    return {**DIVISIONS[division_id]["classes"], **COMMON_OBJECTS}
