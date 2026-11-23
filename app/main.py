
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
from app.vision_service import analyze_frame, warm_up
from app import ocr_service
from app.divisions import DIVISIONS, DEFAULT_DIVISION
import uuid
import httpx

from app.evidence_mapper import build_evidence_preview

from pydantic import BaseModel, Field
from app.conversation_manager import chat


from app.speech_service import transcribe_audio
MAX_SIZE = 20 * 1024 * 1024
ALLOWED_EXTENSIONS = {
    ".wav", ".mp3", ".m4a", ".flac",
    ".webm", ".mp4"
}
BASE_DIR = Path(__file__).resolve().parent.parent
MICROPHONE_PAGE = BASE_DIR / "microphone.html"
APP_URL = os.getenv("APP_URL", "http://127.0.0.1:8000/vision")
MAX_IMAGE_SIZE = 5 * 1024 * 1024

# Where captured evidence records are sent (your backend AI system).
# Leave unset to only return the record to the page.
DOWNSTREAM_AI_URL = os.getenv("DOWNSTREAM_AI_URL")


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
    # Prepare every division's model before accepting requests, so the
    # first frame after switching division is not slow.
    await run_in_threadpool(warm_up)
    # Load the text-reading (OCR) models; the first run downloads them.
    await run_in_threadpool(ocr_service.warm_up)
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
    language: Optional[str] = Form(None),
    division: str = Form("drug_chemistry"),
    field_context: str = Form("general"),
    evidence_class: Optional[str] = Form(None)
):
    if language == "":
        language = None

    extension = Path(
        file.filename or ""
    ).suffix.lower()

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
                        detail="Audio file too large"
                    )

                temp.write(chunk)

        try:
            result = await run_in_threadpool(
                transcribe_audio,
                audio_path,
                language,
                division,
                field_context,
                evidence_class
            )

            return result

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

    finally:
        await file.close()

        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)



@app.get("/vision", include_in_schema=False)
def vision_page():
    return FileResponse(BASE_DIR / "vision.html")


async def _read_image(file: UploadFile) -> bytes:
    if file.content_type not in ("image/jpeg", "image/png"):
        raise HTTPException(
            status_code=400,
            detail="JPEG or PNG required"
        )

    image = await file.read(MAX_IMAGE_SIZE + 1)

    if len(image) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image too large"
        )

    return image


async def _run_analysis(
    image: bytes, division: str, read_text: bool = False
) -> dict:
    if division not in DIVISIONS:
        raise HTTPException(
            status_code=400,
            detail="Invalid division. See /api/vision/divisions"
        )

    try:
        return await run_in_threadpool(
            analyze_frame, image, division, read_text
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/api/vision/divisions")
def get_divisions():
    return [
        {
            "id": key,
            "name": value["name"],
            "classes": list(value["classes"])
        }
        for key, value in DIVISIONS.items()
    ]


@app.post("/api/vision/analyze")
async def analyze_vision(
    file: UploadFile = File(...),
    division: str = Form(DEFAULT_DIVISION),
    read_text: bool = Form(False)
):
    """Live preview: analyze one camera frame (called every ~1s).

    Set read_text=true to also read printed text on evidence objects
    (slower, so the page only asks for it every few seconds).
    """
    image = await _read_image(file)
    return await _run_analysis(image, division, read_text)


@app.post("/api/vision/capture")
async def capture_evidence(
    file: UploadFile = File(...),
    division: str = Form(DEFAULT_DIVISION),
    case_id: Optional[str] = Form(None),
    notes: Optional[str] = Form(None)
):
    """Final capture: build the hand-off record for the downstream AI.

    If DOWNSTREAM_AI_URL is set, the record is POSTed there as JSON.
    """
    image = await _read_image(file)
    result = await _run_analysis(image, division, read_text=True)

    record = {
        "source": "clims-vision",
        "schema_version": 1,
        "capture_id": str(uuid.uuid4()),
        "case_id": case_id,
        "notes": notes,
        "division": result["division"],
        "division_name": result["division_name"],
        "captured_at": result["analyzed_at"],
        "sentence": result["sentence"],
        "evidence": result["evidence"],
        "context_objects": result["context_objects"],
        "detections": result["detections"],
        "image": {"width": result["width"], "height": result["height"]},
        "requires_expert_review": True,
    }

    forwarded = {"enabled": bool(DOWNSTREAM_AI_URL)}

    if DOWNSTREAM_AI_URL:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(DOWNSTREAM_AI_URL, json=record)
            forwarded["status_code"] = response.status_code
            forwarded["ok"] = response.is_success
        except httpx.HTTPError as error:
            forwarded["ok"] = False
            forwarded["error"] = str(error)

    return {**record, "forwarded": forwarded}

# -----------------------------------------
# Conversational Evidence Agent
# -----------------------------------------

class AgentChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str = Field(min_length=1, max_length=1000)


@app.post("/api/agent/chat")
def agent_chat(request: AgentChatRequest):
    try:
        return chat(
            message=request.message,
            session_id=request.session_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    
@app.post("/api/vision/evidence-preview")
async def preview_evidence(
    file: UploadFile = File(...),
    division: str = Form("evidence_intake")
):
    image = await _read_image(file)

    result = await _run_analysis(
        image,
        division,
        read_text=True
    )

    return build_evidence_preview(result)

