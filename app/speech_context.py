
# app/speech_context.py

from app.forensic_terminology import (
    SUPPORTED_LANGUAGES,
    DIVISION_TERMS,
    COMMON_TERMS,
    FIELD_TERMS,
    EVIDENCE_TYPE_TERMS
)


ALLOWED_FIELDS = {
    "general",
    "case_kind",
    "case_date",
    "package_type",
    "evidence_class",
    "evidence_type"
}


def validate_context(
    division="drug_chemistry",
    field_context="general",
    evidence_class=None
):
    if division not in DIVISION_TERMS:
        raise ValueError("Unsupported speech division")

    if field_context not in ALLOWED_FIELDS:
        raise ValueError("Unsupported field context")

    if evidence_class and evidence_class not in EVIDENCE_TYPE_TERMS:
        raise ValueError("Unsupported evidence class")


def build_speech_prompt(
    language,
    division="drug_chemistry",
    field_context="general",
    evidence_class=None
):
    if language not in SUPPORTED_LANGUAGES:
        return None

    validate_context(
        division,
        field_context,
        evidence_class
    )

    terms = []

    # Shared CLIMS terms
    terms.extend(COMMON_TERMS.get(language, []))

    # Division-specific terms
    terms.extend(
        DIVISION_TERMS[division].get(language, [])
    )

    # Terms for the active CLIMS form field
    if field_context in FIELD_TERMS:
        terms.extend(
            FIELD_TERMS[field_context].get(language, [])
        )

    # Evidence-type vocabulary depends on evidence class. Put it first so
    # it is never cut off by the length limit below.
    if field_context == "evidence_type" and evidence_class:
        terms = EVIDENCE_TYPE_TERMS[evidence_class].get(
            language, []
        ) + terms

    # Remove duplicates without changing order
    unique_terms = list(dict.fromkeys(terms))

    # Keep the prompt short to avoid overwhelming Whisper
    return ", ".join(unique_terms[:35])
