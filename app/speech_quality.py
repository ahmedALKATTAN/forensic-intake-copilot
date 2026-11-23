
# app/speech_quality.py

import re


LOW_WORD_PROBABILITY = 0.35

CRITICAL_NUMBER_PATTERN = re.compile(r"\d+")


def check_transcription_quality(transcript, segments):
    uncertain_words = []

    for segment in segments:
        for word in segment.get("words", []):
            probability = word.get("probability")

            if (
                probability is not None
                and probability < LOW_WORD_PROBABILITY
            ):
                uncertain_words.append({
                    "word": word["word"],
                    "start": word["start"],
                    "end": word["end"],
                    "probability": probability
                })

    numbers = CRITICAL_NUMBER_PATTERN.findall(transcript)

    warnings = []

    if not transcript.strip():
        warnings.append(
            "No speech was recognized. "
            "Check the recording before continuing."
        )

    if uncertain_words:
        warnings.append(
            "Some recognized words have low model probability."
        )

    if numbers:
        warnings.append(
            "Verify all case numbers, quantities and identifiers "
            "against the original recording."
        )

    return {
        "needs_review": True,
        "uncertain_words": uncertain_words,
        "numbers_detected": numbers,
        "warnings": warnings,
        "note": (
            "Word probabilities are not calibrated accuracy "
            "percentages. Missing or incorrect words may not "
            "be flagged."
        )
    }
