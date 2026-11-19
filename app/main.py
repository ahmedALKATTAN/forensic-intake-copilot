
from fastapi import (
    FastAPI, UploadFile, File,
    Form, HTTPException
)
from fastapi.concurrency import run_in_threadpool
from pathlib import Path
import tempfile
import os
import multiprocessing
import threading
import webbrowser
from contextlib import asynccontextmanager
from typing import Optional

from app.speech_service import transcribe_audio

MAX_SIZE = 20 * 1024 * 1024
ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac"}

SWAGGER_URL = os.getenv("SWAGGER_URL", "http://127.0.0.1:8000/docs")


def open_swagger_in_browser():
    """Open Swagger UI once per server run (not again on every --reload)."""
    if os.getenv("OPEN_SWAGGER", "1") == "0":
        return

    # With --reload, each restart is a new child of the same reloader
    # process, so key the marker on the parent PID to open only once.
    parent = multiprocessing.parent_process()
    run_id = parent.pid if parent else os.getpid()
    marker = Path(tempfile.gettempdir()) / f"swagger_opened_{run_id}"

    if marker.exists():
        return
    marker.touch()

    threading.Timer(1.0, webbrowser.open, args=[SWAGGER_URL]).start()


@asynccontextmanager
async def lifespan(app: FastAPI):
    open_swagger_in_browser()
    yield


app = FastAPI(
    title="CLIMS Toxicology Speech AI",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
def home():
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
