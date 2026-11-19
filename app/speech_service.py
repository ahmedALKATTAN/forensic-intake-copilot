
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
        initial_prompt=get_vocabulary(language),
        vad_filter=True
    )

    # Consuming the segments performs transcription
    text = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    return {
        "language": info.language,
        "transcript": text,
        "status": "pending_review"
    }
