
from pathlib import Path
from faster_whisper import WhisperModel
from app.vocabulary import get_vocabulary

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "whisper-small"

# Load the AI model only from local files
model = WhisperModel(
    str(MODEL_PATH),
    device="cpu",
    compute_type="int8",
    local_files_only=True
)


def transcribe_audio(audio_path, language=None):
    if language not in (None, "en", "tr", "ar"):
        raise ValueError("Unsupported language")

    segments, info = model.transcribe(
        str(audio_path),
        language=language,
        task="transcribe",
        beam_size=5,
        temperature=0,
        vad_filter=True,
        vad_parameters={
            "min_silence_duration_ms": 500
        },
        word_timestamps=True,
        initial_prompt=get_vocabulary(language),
        condition_on_previous_text=False
    )

    results = []
    transcript_parts = []

    for segment in segments:
        transcript_parts.append(segment.text.strip())

        results.append({
            "start": round(segment.start, 2),
            "end": round(segment.end, 2),
            "text": segment.text.strip(),
            "words": [
                {
                    "word": word.word,
                    "start": round(word.start, 2),
                    "end": round(word.end, 2),
                    "probability": round(
                        word.probability, 3
                    )
                }
                for word in (segment.words or [])
            ]
        })

    return {
        "language": info.language,
        "language_probability": round(
            info.language_probability, 3
        ),
        "transcript": " ".join(transcript_parts),
        "segments": results,
        "status": "pending_review"
    }
