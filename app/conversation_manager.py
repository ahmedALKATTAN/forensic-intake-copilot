
# app/conversation_manager.py

import re
import time
import uuid
from threading import RLock

# DEMO ONLY: Replace with official CLIMS class/type IDs.
EVIDENCE_TYPES = {
    "anal_swab": {
        "name": "Anal Swab",
        "class": "Biological",
        "aliases": ["anal swab", "anal swabs"],
    },
    "blood_tube": {
        "name": "Blood Tube",
        "class": "Biological",
        "aliases": ["blood tube", "blood tubes"],
    },
    "buccal_swab": {
        "name": "Buccal Swab",
        "class": "Biological",
        "aliases": ["buccal swab", "buccal swabs"],
    },
    "blood_sample": {
        "name": "Blood Sample",
        "class": "Biological",
        "aliases": ["blood sample", "blood samples"],
    },
}

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3,
    "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9,
    "ten": 10,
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
                    "type_id": key,
                    "quantity": count
                })

    found.sort(key=lambda x: x["position"])

    # Avoid duplicate matches of different aliases
    # at the same location.
    output = []
    positions = set()

    for item in found:
        if item["position"] not in positions:
            output.append(item)
            positions.add(item["position"])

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
