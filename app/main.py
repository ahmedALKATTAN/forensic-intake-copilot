
from fastapi import (
    FastAPI, UploadFile, File,
    Form, HTTPException
)
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from pathlib import Path
import tempfile
import os
import multiprocessing
import threading
import webbrowser
from contextlib import asynccontextmanager
from typing import Optional
from app.vision_service import analyze_frame

from app.speech_service import transcribe_audio
MAX_SIZE = 20 * 1024 * 1024
ALLOWED_EXTENSIONS = {
    ".wav", ".mp3", ".m4a", ".flac",
    ".webm", ".mp4"
}
BASE_DIR = Path(__file__).resolve().parent.parent
MICROPHONE_PAGE = BASE_DIR / "microphone.html"
APP_URL = os.getenv("APP_URL", "http://127.0.0.1:8000/vision")


def open_app_in_browser():
    """Open the app page once per server run (not again on every --reload)."""
    if os.getenv("OPEN_BROWSER", "1") == "0":
        return

    # With --reload, each restart is a new child of the same reloader
    # process, so key the marker on the parent PID to open only once.
    parent = multiprocessing.parent_process()
    run_id = parent.pid if parent else os.getpid()
    marker = Path(tempfile.gettempdir()) / f"clims_opened_{run_id}"

    if marker.exists():
        return
    marker.touch()

    threading.Timer(1.0, webbrowser.open, args=[APP_URL]).start()


@asynccontextmanager
async def lifespan(app: FastAPI):
    open_app_in_browser()
    yield


app = FastAPI(
    title="CLIMS Toxicology Speech AI",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(MICROPHONE_PAGE)


@app.get("/health")
def health():
    return {"message": "CLIMS Speech AI is running"}

@app.post("/api/speech/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    language: Optional[str] = Form(None)
):
    if language not in (None, "en", "tr", "ar"):
        raise HTTPException(
            status_code=400,
            detail="Use en, tr, or ar"
        )

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio file"
        )

    audio_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp:
            audio_path = temp.name
            size = 0

            while chunk := await file.read(1024 * 1024):
                size += len(chunk)

                if size > MAX_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File too large"
                    )

                temp.write(chunk)

        result = await run_in_threadpool(
            transcribe_audio,
            audio_path,
            language
        )

        return result

    finally:
        await file.close()

        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

@app.get("/vision", include_in_schema=False)
def vision_page():
    return FileResponse(BASE_DIR / "vision.html")


@app.post("/api/vision/analyze")
async def analyze_vision(file: UploadFile = File(...)):
    if file.content_type not in (
        "image/jpeg",
        "image/png"
    ):
        raise HTTPException(
            status_code=400,
            detail="JPEG or PNG required"
        )

    image = await file.read(5 * 1024 * 1024 + 1)

    if len(image) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image too large"
        )

    try:
        return await run_in_threadpool(
            analyze_frame, image
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
