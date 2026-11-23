
# app/conversation_manager.py

import re
import time
import uuid
from threading import RLock

# DEMO ONLY: Replace with official CLIMS class/type IDs.


def _plural(word):
    irregular = {"knife": "knives", "money": "money", "cash": "cash",
                 "ash": "ash", "jewelry": "jewelry", "powder": "powders"}
    last = word.split()[-1]
    if last in irregular:
        plural = irregular[last]
    elif last.endswith(("s", "sh", "ch", "x")):
        plural = last + "es"
    elif last.endswith("y") and last[-2:-1] not in "aeiou":
        plural = last[:-1] + "ies"
    else:
        plural = last + "s"
    return word[: len(word) - len(last)] + plural


def _type(name, evidence_class, en, tr=(), ar=()):
    """One evidence type. English aliases get their plural automatically;
    Turkish and Arabic aliases are listed as spoken."""
    aliases = []
    for alias in en:
        aliases += [alias, _plural(alias)]
    aliases += list(tr) + list(ar)
    # Longest first, so "anal swab" wins over "swab".
    aliases = sorted(set(aliases), key=len, reverse=True)
    return {"name": name, "class": evidence_class, "aliases": aliases}


EVIDENCE_TYPES = {
    # ---- Biological ----
    "anal_swab": _type("Anal Swab", "Biological",
                       ["anal swab", "rectal swab"],
                       ["anal sürüntü", "rektal sürüntü"], ["مسحة شرجية"]),
    "buccal_swab": _type("Buccal Swab", "Biological",
                         ["buccal swab", "oral swab", "mouth swab", "cheek swab"],
                         ["yanak içi sürüntü", "ağız sürüntüsü"],
                         ["مسحة فموية", "مسحة الخد"]),
    "vaginal_swab": _type("Vaginal Swab", "Biological",
                          ["vaginal swab"], ["vajinal sürüntü"], ["مسحة مهبلية"]),
    "penile_swab": _type("Penile Swab", "Biological",
                         ["penile swab"], ["penil sürüntü"], ["مسحة قضيبية"]),
    "skin_swab": _type("Skin Swab", "Biological",
                       ["skin swab", "body swab"], ["deri sürüntüsü"],
                       ["مسحة جلدية"]),
    "nasal_swab": _type("Nasal Swab", "Biological",
                        ["nasal swab", "nose swab"], ["burun sürüntüsü"],
                        ["مسحة أنفية"]),
    "swab": _type("Swab", "Biological",
                  ["swab"], ["sürüntü", "svap"], ["مسحة"]),
    "blood_tube": _type("Blood Tube", "Biological",
                        ["blood tube"], ["kan tüpü"], ["أنبوب دم"]),
    "blood_sample": _type("Blood Sample", "Biological",
                          ["blood sample"], ["kan örneği", "kan numunesi"],
                          ["عينة دم"]),
    "blood_stain": _type("Blood Stain", "Biological",
                         ["blood stain", "bloodstain", "blood spot"],
                         ["kan lekesi"], ["بقعة دم"]),
    "urine_sample": _type("Urine Sample", "Biological",
                          ["urine sample"], ["idrar örneği"], ["عينة بول"]),
    "hair_sample": _type("Hair Sample", "Biological",
                         ["hair sample", "hair"], ["saç örneği", "saç"],
                         ["عينة شعر", "شعر"]),
    "fingernail": _type("Fingernail Clipping", "Biological",
                        ["fingernail clipping", "nail clipping",
                         "fingernail scraping"],
                        ["tırnak kesiği", "tırnak kazıntısı"],
                        ["قلامة أظافر"]),
    "cigarette_butt": _type("Cigarette Butt", "Biological",
                            ["cigarette butt"], ["sigara izmariti"],
                            ["عقب سيجارة"]),
    "sexual_assault_kit": _type("Sexual Assault Kit", "Biological",
                                ["sexual assault kit", "rape kit"],
                                ["cinsel saldırı kiti"],
                                ["طقم الاعتداء الجنسي"]),

    # ---- Chemical / drugs ----
    "tablet": _type("Tablet", "Chemical",
                    ["tablet", "pill"], ["tablet", "hap"], ["قرص", "حبة", "أقراص"]),
    "capsule": _type("Capsule", "Chemical",
                     ["capsule"], ["kapsül"], ["كبسولة", "كبسولات"]),
    "powder": _type("Powder", "Chemical",
                    ["powder", "white powder"], ["toz", "beyaz toz"],
                    ["مسحوق"]),
    "plant_material": _type("Plant Material", "Chemical",
                            ["plant material", "dried plant"],
                            ["bitkisel materyal", "kuru bitki"],
                            ["مواد نباتية"]),
    "blister_pack": _type("Blister Pack", "Chemical",
                          ["blister pack"], ["blister ambalaj"], ["شريط أقراص"]),
    "medicine_box": _type("Medicine Box", "Chemical",
                          ["medicine box", "drug box"], ["ilaç kutusu"],
                          ["علبة دواء"]),
    "ampoule": _type("Ampoule", "Chemical",
                     ["ampoule", "ampule"], ["ampul"], ["أمبولة"]),
    "vial": _type("Vial", "Chemical",
                  ["vial"], ["flakon"], ["قارورة"]),
    "syringe": _type("Syringe", "Chemical",
                     ["syringe"], ["enjektör", "şırınga"],
                     ["حقنة"]),
    "liquid_sample": _type("Liquid Sample", "Chemical",
                           ["liquid sample"], ["sıvı numune"], ["عينة سائلة"]),

    # ---- Digital ----
    "mobile_phone": _type("Mobile Phone", "Digital",
                          ["mobile phone", "cell phone", "smartphone", "phone"],
                          ["cep telefonu", "telefon"], ["هاتف محمول", "هاتف", "جوال"]),
    "laptop": _type("Laptop", "Digital",
                    ["laptop", "notebook computer"],
                    ["dizüstü bilgisayar", "laptop"], ["حاسوب محمول", "لابتوب"]),
    "tablet_computer": _type("Tablet Computer", "Digital",
                             ["tablet computer", "ipad"],
                             ["tablet bilgisayar"], ["جهاز لوحي"]),
    "desktop_computer": _type("Desktop Computer", "Digital",
                              ["desktop computer", "computer case"],
                              ["masaüstü bilgisayar", "kasa"],
                              ["حاسوب مكتبي"]),
    "hard_drive": _type("Hard Drive", "Digital",
                        ["hard drive", "hard disk", "external hard drive"],
                        ["sabit disk", "harici disk"], ["قرص صلب"]),
    "usb_drive": _type("USB Flash Drive", "Digital",
                       ["usb flash drive", "flash drive", "usb stick",
                        "usb drive"],
                       ["usb bellek", "flash bellek"], ["فلاشة", "ذاكرة فلاش"]),
    "memory_card": _type("Memory Card", "Digital",
                         ["memory card", "sd card"], ["hafıza kartı"],
                         ["بطاقة ذاكرة"]),
    "sim_card": _type("SIM Card", "Digital",
                      ["sim card"], ["sim kart"], ["شريحة", "بطاقة سيم"]),
    "smartwatch": _type("Smartwatch", "Digital",
                        ["smartwatch", "smart watch"], ["akıllı saat"],
                        ["ساعة ذكية"]),
    "digital_camera": _type("Digital Camera", "Digital",
                            ["digital camera", "camera"], ["fotoğraf makinesi", "kamera"],
                            ["كاميرا"]),
    "cctv_recorder": _type("CCTV Recorder", "Digital",
                           ["cctv recorder", "dvr", "nvr"], ["kamera kayıt cihazı"],
                           ["مسجل كاميرات"]),

    # ---- Financial ----
    "banknote": _type("Banknote", "Financial",
                      ["banknote", "bank note", "money", "cash"],
                      ["banknot", "para", "nakit"], ["نقود", "أوراق نقدية", "عملة ورقية"]),
    "coin": _type("Coin", "Financial",
                  ["coin"], ["madeni para"], ["عملة معدنية"]),
    "credit_card": _type("Credit Card", "Financial",
                         ["credit card", "debit card", "bank card",
                          "payment card"],
                         ["kredi kartı", "banka kartı"],
                         ["بطاقة ائتمان", "بطاقة بنكية"]),
    "wallet": _type("Wallet", "Financial",
                    ["wallet", "purse"], ["cüzdan"], ["محفظة"]),
    "check": _type("Bank Check", "Financial",
                   ["bank check", "cheque"], ["çek"], ["شيك"]),

    # ---- Identity documents ----
    "id_card": _type("ID Card", "Identity Document",
                     ["id card", "identity card", "national id"],
                     ["kimlik kartı", "kimlik"], ["بطاقة هوية", "هوية"]),
    "passport": _type("Passport", "Identity Document",
                      ["passport"], ["pasaport"], ["جواز سفر", "جواز"]),
    "driver_license": _type("Driver License", "Identity Document",
                            ["driver license", "driving license",
                             "driver's license"],
                            ["ehliyet", "sürücü belgesi"], ["رخصة قيادة"]),

    # ---- Documents ----
    "business_card": _type("Business Card", "Document",
                           ["business card", "visiting card"],
                           ["kartvizit"], ["بطاقة عمل", "كرت شخصي"]),
    "document": _type("Document", "Document",
                      ["document", "paper", "sheet of paper"],
                      ["belge", "evrak", "kağıt"], ["وثيقة", "مستند", "ورقة"]),
    "handwritten_note": _type("Handwritten Note", "Document",
                              ["handwritten note", "note", "letter"],
                              ["el yazısı not", "mektup"],
                              ["ملاحظة مكتوبة", "رسالة"]),
    "notebook": _type("Notebook", "Document",
                      ["notebook", "diary"], ["defter", "ajanda"], ["دفتر"]),
    "receipt": _type("Receipt", "Document",
                     ["receipt", "invoice"], ["fiş", "fatura"], ["إيصال", "فاتورة"]),
    "envelope": _type("Envelope", "Document",
                      ["envelope"], ["zarf"], ["ظرف"]),
    "pen": _type("Pen", "Document",
                 ["pen", "ballpoint pen"], ["kalem", "tükenmez kalem"], ["قلم"]),
    "pencil": _type("Pencil", "Document",
                    ["pencil"], ["kurşun kalem"], ["قلم رصاص"]),

    # ---- Firearms ----
    "handgun": _type("Handgun", "Firearms",
                     ["handgun", "pistol", "gun", "revolver"],
                     ["tabanca", "silah"], ["مسدس", "سلاح"]),
    "rifle": _type("Rifle", "Firearms",
                   ["rifle", "shotgun"], ["tüfek"], ["بندقية"]),
    "cartridge_case": _type("Cartridge Case", "Firearms",
                            ["cartridge case", "shell casing", "casing"],
                            ["kovan"], ["ظرف فارغ", "فارغ طلقة"]),
    "bullet": _type("Bullet", "Firearms",
                    ["bullet", "projectile"], ["mermi", "çekirdek"],
                    ["رصاصة", "مقذوف"]),
    "magazine": _type("Magazine", "Firearms",
                      ["magazine"], ["şarjör"], ["مخزن"]),

    # ---- Physical ----
    "knife": _type("Knife", "Physical",
                   ["knife", "blade"], ["bıçak"], ["سكين"]),
    "keys": _type("Keys", "Physical",
                  ["key", "keys"], ["anahtar"], ["مفتاح", "مفاتيح"]),
    "watch": _type("Watch", "Physical",
                   ["watch", "wristwatch"], ["kol saati", "saat"], ["ساعة"]),
    "jewelry": _type("Jewelry", "Physical",
                     ["jewelry", "jewellery", "ring", "necklace", "bracelet"],
                     ["mücevher", "yüzük", "kolye", "bilezik"],
                     ["مجوهرات", "خاتم", "قلادة"]),
    "eyeglasses": _type("Eyeglasses", "Physical",
                        ["eyeglasses", "glasses", "sunglasses"],
                        ["gözlük", "güneş gözlüğü"], ["نظارة"]),
    "clothing": _type("Clothing", "Physical",
                      ["clothing", "clothes", "shirt", "trousers", "jacket"],
                      ["giysi", "kıyafet", "gömlek", "pantolon", "ceket"],
                      ["ملابس", "قميص", "بنطال"]),
    "shoe": _type("Shoe", "Physical",
                  ["shoe"], ["ayakkabı"], ["حذاء"]),
    "bag": _type("Bag", "Physical",
                 ["handbag", "backpack", "bag"], ["çanta", "sırt çantası"],
                 ["حقيبة"]),
    "lighter": _type("Lighter", "Physical",
                     ["lighter"], ["çakmak"], ["ولاعة"]),
}

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3,
    "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9,
    "ten": 10,
    # Turkish ("on" = ten is left out: it is also an English word)
    "bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5,
    "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9,
    # Arabic
    "واحد": 1, "اثنان": 2, "اثنين": 2, "ثلاثة": 3, "ثلاث": 3,
    "أربعة": 4, "أربع": 4, "خمسة": 5, "خمس": 5, "ستة": 6, "ست": 6,
    "سبعة": 7, "سبع": 7, "ثمانية": 8, "ثماني": 8, "تسعة": 9, "تسع": 9,
    "عشرة": 10, "عشر": 10,
}

NUMBER_PATTERN = (
    r"(?:\d+|" + "|".join(NUMBER_WORDS) + r")"
)

YES = {"yes", "correct", "confirm", "yes please", "that's correct"}
NO = {"no", "incorrect", "not correct"}
CANCEL = {"cancel", "stop", "abort", "start over"}

MAX_ITEMS = 20
SESSION_TTL = 1800

sessions = {}
lock = RLock()


def normalize(text):
    return re.sub(
        r"\s+", " ", text.strip().lower()
    ).strip(" .!?")


def to_number(value):
    value = value.lower()
    return int(value) if value.isdigit() else NUMBER_WORDS.get(value)


def requested_record_count(text):
    match = re.search(
        rf"\b({NUMBER_PATTERN})\s+"
        r"(?:separate\s+)?(?:evidences?|evidence records?)\b",
        text,
        re.I
    )
    return to_number(match.group(1)) if match else None


def parse_items(text):
    found = []

    for key, spec in EVIDENCE_TYPES.items():
        for alias in spec["aliases"]:
            pattern = (
                rf"\b(?:(?P<count>{NUMBER_PATTERN})\s+)?"
                rf"{re.escape(alias)}\b"
            )

            for match in re.finditer(pattern, text, re.I):
                value = match.group("count")
                count = to_number(value) if value else 1

                found.append({
                    "position": match.start(),
                    "end": match.end(),
                    "type_id": key,
                    "quantity": count
                })

    # When aliases overlap ("anal swab" and "swab", "blood sample" and
    # "blood"), keep the longest match and drop the shorter ones inside it.
    found.sort(key=lambda x: (x["position"], -(x["end"] - x["position"])))

    output = []
    taken_until = -1

    for item in found:
        if item["position"] >= taken_until:
            output.append(item)
            taken_until = item["end"]

    for item in output:
        item.pop("end")

    return output


def make_record(type_id, quantity=1):
    return {
        "item": 0,
        "evidence_number": None,
        "evidence_class": EVIDENCE_TYPES[type_id]["class"],
        "evidence_type": EVIDENCE_TYPES[type_id]["name"],
        "type_id": type_id,
        "quantity": quantity,
        "confirmed": False,
        "number_confirmed": False,
    }


def renumber(records):
    for index, record in enumerate(records):
        record["item"] = index + 1


def new_session():
    return {
        "session_id": str(uuid.uuid4()),
        "intent": None,
        "stage": "idle",
        "status": "active",
        "requested_count": None,
        "record_mode": None,
        "records": [],
        "current_index": 0,
        "pending_number": None,
        "updated_at": time.monotonic(),
    }


def response(session, reply):
    records = session["records"]
    classes = {r["evidence_class"] for r in records}
    types = {r["evidence_type"] for r in records}

    return {
        "session_id": session["session_id"],
        "intent": session["intent"],
        "state": session["stage"],
        "status": session["status"],
        "reply": reply,
        "requires_confirmation": (
            session["stage"].startswith("confirm_")
            and session["status"] == "active"
        ),
        "draft": {
            "evidence_class": (
                next(iter(classes)) if len(classes) == 1
                else "Mixed" if classes else None
            ),
            "evidence_type": (
                next(iter(types)) if len(types) == 1
                else "Multiple types" if types else None
            ),
            "quantity": sum(r["quantity"] for r in records),
            "record_mode": session["record_mode"],
            "records": [
                {k: v for k, v in r.items() if k != "type_id"}
                for r in records
            ],
        },
        "saved_to_clims": False,
    }


def collect_next(session):
    records = session["records"]
    expected = session["requested_count"]

    if not records:
        session["stage"] = "ask_item"
        return (
            "What is the evidence type? "
            "For example: Anal Swab or Blood Tube."
        )

    if expected is not None and len(records) < expected:
        session["stage"] = "ask_missing"
        return (
            f"You requested {expected} evidence records, "
            f"but described {len(records)}. "
            f"What is evidence item {len(records) + 1}?"
        )

    if expected is not None and len(records) > expected:
        session["stage"] = "ask_count"
        return (
            f"You requested {expected} records, but I "
            f"identified {len(records)} evidence items. "
            "Please enter the correct record count."
        )

    if (
        expected is None
        and len(records) == 1
        and records[0]["quantity"] > 1
        and session["record_mode"] is None
    ):
        session["stage"] = "ask_structure"
        qty = records[0]["quantity"]
        return (
            f"You mentioned {qty} "
            f"{records[0]['evidence_type']} items. "
            f"Do you want {qty} separate evidence records "
            f"or one record with quantity {qty}?"
        )

    if session["record_mode"] is None:
        session["record_mode"] = (
            "separate" if len(records) > 1 else "single"
        )

    session["stage"] = "confirm_action"

    description = "; ".join(
        f"{r['item']}. {r['evidence_type']} "
        f"(quantity {r['quantity']})"
        for r in records
    )

    return (
        f"I identified {len(records)} evidence record(s): "
        f"{description}. Would you like to proceed?"
    )


def confirm_current_item(session):
    index = session["current_index"]

    if index >= len(session["records"]):
        session["current_index"] = 0
        session["stage"] = "ask_number"
        return number_question(session)

    record = session["records"][index]
    session["stage"] = "confirm_item"

    return (
        f"Evidence {index + 1}: "
        f"Class {record['evidence_class']}, "
        f"Type {record['evidence_type']}, "
        f"Quantity {record['quantity']}. "
        "Is that correct?"
    )


def number_question(session):
    index = session["current_index"] + 1
    return (
        f"What is the exact evidence number "
        f"for evidence {index}? "
        "You can type the identifier to avoid speech errors."
    )


def final_question(session):
    session["stage"] = "confirm_final"

    lines = ["Final evidence draft:"]

    for record in session["records"]:
        lines.append(
            f"{record['item']}. "
            f"{record['evidence_type']} | "
            f"Number: {record['evidence_number']} | "
            f"Quantity: {record['quantity']}"
        )

    lines.append(
        "Do you approve this draft? "
        "Nothing will be saved to AI Agent."
    )
    return "\n".join(lines)


def add_spoken_items(session, text):
    items = parse_items(text)

    for item in items:
        if len(session["records"]) >= MAX_ITEMS:
            break

        session["records"].append(
            make_record(item["type_id"], item["quantity"])
        )

    renumber(session["records"])
    return bool(items)


def handle(session, message):
    text = normalize(message)
    stage = session["stage"]

    if text in CANCEL:
        session["stage"] = "cancelled"
        session["status"] = "cancelled"
        return response(session, "Cancelled. Nothing was created.")

    if session["status"] != "active":
        return response(
            session,
            "This conversation has ended. Start a new conversation."
        )

    if stage == "idle":
        # Accept both "evidence" and "evidences".
        wants_create = (
            bool(re.search(r"\b(create|add|register)\b", text))
            and bool(re.search(r"\bevidences?\b", text))
        )

        if not wants_create:
            return response(
                session,
                "I can help create evidence drafts. "
                "For example: Create three evidences, "
                "one anal swab and two blood tubes."
            )

        session["intent"] = "create_evidence"
        session["requested_count"] = requested_record_count(text)

        if (
            session["requested_count"] is not None
            and not 1 <= session["requested_count"] <= MAX_ITEMS
        ):
            return response(
                session,
                "Please request between 1 and 20 evidence records."
            )

        add_spoken_items(session, message)
        return response(session, collect_next(session))

    if stage in {"ask_item", "ask_missing"}:
        if not add_spoken_items(session, message):
            return response(
                session,
                "I could not identify the evidence type. "
                "Please say Anal Swab, Blood Tube, "
                "Buccal Swab, or Blood Sample."
            )
        return response(session, collect_next(session))

    if stage == "ask_count":
        count = to_number(text)

        if count is None or not 1 <= count <= MAX_ITEMS:
            return response(
                session,
                "Please provide a number from 1 to 20."
            )

        session["requested_count"] = count
        return response(session, collect_next(session))

    if stage == "ask_structure":
        if "separate" in text:
            original = session["records"][0]
            qty = original["quantity"]
            session["records"] = [
                make_record(original["type_id"])
                for _ in range(qty)
            ]
            session["record_mode"] = "separate"
            renumber(session["records"])

        elif "one" in text or "single" in text:
            session["record_mode"] = "single"

        else:
            return response(
                session,
                "Please say Separate records, "
                "or One record with quantity."
            )

        return response(session, collect_next(session))

    if stage == "confirm_action":
        if text in YES:
            session["current_index"] = 0
            return response(session, confirm_current_item(session))

        if text in NO:
            session["status"] = "cancelled"
            session["stage"] = "cancelled"
            return response(session, "Cancelled. No records created.")

        return response(session, "Please answer Yes or No.")

    if stage == "confirm_item":
        if text in YES:
            session["records"][session["current_index"]]["confirmed"] = True
            session["current_index"] += 1
            return response(session, confirm_current_item(session))

        if text in NO:
            session["stage"] = "correct_item"
            return response(
                session,
                "What is the correct evidence type "
                "for this item?"
            )

        return response(session, "Please answer Yes or No.")

    if stage == "correct_item":
        items = parse_items(message)

        if len(items) != 1:
            return response(
                session,
                "Please provide exactly one evidence type."
            )

        index = session["current_index"]
        old = session["records"][index]
        corrected = make_record(
            items[0]["type_id"],
            old["quantity"]
        )
        corrected["item"] = index + 1
        session["records"][index] = corrected

        return response(session, confirm_current_item(session))

    if stage == "ask_number":
        candidate = re.sub(
            r"^evidence\s+(?:number|no\.?)\s*(?:is|:|#)?\s*",
            "",
            message.strip(),
            flags=re.I
        ).strip(" .")

        if not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9-]{0,39}",
            candidate
        ):
            return response(
                session,
                "Please enter the exact evidence number, "
                "for example BIO-125."
            )

        if candidate.strip().lower() in {
            "yes", "no", "confirm", "correct",
            "cancel", "approved"
        }:
            return response(
                session,
                "That is a confirmation word, not an evidence "
                "number. Please enter the actual evidence number."
            )


        value = candidate.upper()

        if any(
            r["evidence_number"] == value
            for r in session["records"]
        ):
            return response(
                session,
                "This number is already used in the draft. "
                "Please provide a different number."
            )

        session["pending_number"] = value
        session["stage"] = "confirm_number"
        return response(
            session,
            f"Please confirm evidence "
            f"{session['current_index'] + 1} number: "
            f"{value}. Is that correct?"
        )

    if stage == "confirm_number":
        if text in YES:
            record = session["records"][session["current_index"]]
            record["evidence_number"] = session["pending_number"]
            record["number_confirmed"] = True
            session["pending_number"] = None
            session["current_index"] += 1

            if session["current_index"] < len(session["records"]):
                session["stage"] = "ask_number"
                return response(session, number_question(session))

            return response(session, final_question(session))

        if text in NO:
            session["pending_number"] = None
            session["stage"] = "ask_number"
            return response(
                session,
                "Please enter the correct evidence number."
            )

        return response(session, "Please answer Yes or No.")

    if stage == "confirm_final":
        if text in YES:
            all_confirmed = all(
                r["confirmed"] and r["number_confirmed"]
                for r in session["records"]
            )

            if not all_confirmed:
                return response(
                    session,
                    "Some evidence details remain unconfirmed."
                )

            session["stage"] = "approved_draft"
            session["status"] = "approved_draft"
            return response(
                session,
                "All evidence records are approved as a draft. "
                "Nothing has been saved to AI Agent."
            )

        if text in NO:
            session["status"] = "cancelled"
            session["stage"] = "cancelled"
            return response(
                session,
                "Draft rejected. Start a new conversation "
                "to make corrections."
            )

        return response(session, "Please answer Yes or No.")

    return response(
        session,
        "Unexpected state. Please start a new conversation."
    )


def chat(message, session_id=None):
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty")

    if len(message) > 1000:
        raise ValueError("Message is too long")

    with lock:
        now = time.monotonic()

        expired = [
            sid for sid, s in sessions.items()
            if now - s["updated_at"] > SESSION_TTL
        ]

        for sid in expired:
            del sessions[sid]

        if session_id:
            session = sessions.get(session_id)
            if session is None:
                raise ValueError(
                    "Conversation expired or not found. "
                    "Start a new conversation."
                )
        else:
            session = new_session()
            sessions[session["session_id"]] = session

        session["updated_at"] = now
        return handle(session, message)
