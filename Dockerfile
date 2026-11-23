# AI Agent Speech + Vision (FastAPI)
#
# Build:  docker compose build
# Run:    docker compose up        -> http://localhost:8090
#
# Inside the container the app always listens on 8000; docker-compose.yml
# maps it to host port 8090 (override with APP_PORT=xxxx).
#
# The AI models are NOT baked into the image. They are mounted at runtime:
#   ./models  -> /app/models   (Whisper speech model, required)
#   ./weights -> /app/weights  (YOLO-World, CLIP, EasyOCR; downloaded if missing)

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    # No desktop browser inside a container.
    OPEN_BROWSER=0

# System libraries:
#   libgl1, libglib2.0-0 -> OpenCV (used by YOLO and EasyOCR)
#   git                  -> installs the CLIP package from GitHub
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# CPU-only PyTorch first: the default PyPI build includes GPU (CUDA)
# libraries and makes the image several GB bigger.
RUN pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Python dependencies (cached as a layer until requirements.txt changes).
COPY requirements.txt .
RUN pip install -r requirements.txt

# Application code.
COPY app ./app
COPY microphone.html vision.html ./

# Run as a non-root user.
RUN useradd --create-home appuser \
    && mkdir -p /app/models /app/weights \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Model loading takes a while on start, so give the check time.
HEALTHCHECK --interval=30s --timeout=5s --start-period=300s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
