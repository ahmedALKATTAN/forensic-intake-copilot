
# app/speech_service.py

from pathlib import Path

from faster_whisper import WhisperModel

from app.forensic_terminology import SUPPORTED_LANGUAGES
from app.speech_context import (
    build_speech_prompt,
    validate_context
)
from app.speech_quality import check_transcription_quality


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "whisper-small"

if not MODEL_PATH.is_dir():
    raise RuntimeError(
        f"Whisper model not found: {MODEL_PATH}"
    )

# Load the existing local model.
model = WhisperModel(
    str(MODEL_PATH),
    device="cpu",
    compute_type="int8",
    local_files_only=True
)


def transcribe_audio(
    audio_path,
    language=None,
    division="drug_chemistry",
    field_context="general",
    evidence_class=None
):
    if language is not None:
        if language not in SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported language")

    validate_context(
        division,
        field_context,
        evidence_class
    )

    detected_language = language
    language_probability = None

    # Detect language before building a language-specific prompt.
    # Whisper can return language metadata without consuming
    # its lazy transcription segment generator.
    if language is None:
        _, detection_info = model.transcribe(
            str(audio_path),
            language=None,
            task="transcribe",
            beam_size=1,
            vad_filter=True
        )

        detected_language = detection_info.language
        language_probability = round(
            detection_info.language_probability, 3
        )

        if detected_language not in SUPPORTED_LANGUAGES:
            raise ValueError(
                "Detected language is not supported: "
                + str(detected_language)
            )

    prompt = build_speech_prompt(
        language=detected_language,
        division=division,
        field_context=field_context,
        evidence_class=evidence_class
    )

    segments, info = model.transcribe(
        str(audio_path),
        language=detected_language,
        task="transcribe",
        beam_size=5,
        temperature=0,
        vad_filter=True,
        vad_parameters={
            "min_silence_duration_ms": 500
        },
        word_timestamps=True,
        initial_prompt=prompt,
        condition_on_previous_text=False
    )

    results = []
    transcript_parts = []

    for segment in segments:
        text = segment.text.strip()

        if not text:
            continue

        transcript_parts.append(text)

        words = []

        for word in (segment.words or []):
            words.append({
                "word": word.word,
                "start": round(word.start, 2),
                "end": round(word.end, 2),
                "probability": round(
                    word.probability, 3
                )
            })

        results.append({
            "start": round(segment.start, 2),
            "end": round(segment.end, 2),
            "text": text,
            "words": words
        })

    transcript = " ".join(transcript_parts)

    quality = check_transcription_quality(
        transcript,
        results
    )

    if language_probability is None:
        language_probability = round(
            info.language_probability, 3
        )

    return {
        "language": detected_language,
        "language_probability": language_probability,
        "division": division,
        "field_context": field_context,
        "evidence_class_context": evidence_class,
        "transcript": transcript,
        "segments": results,
        "quality": quality,
        "status": "pending_review"
    }
