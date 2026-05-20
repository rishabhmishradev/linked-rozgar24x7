FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8000
ENV GOOGLE_API_KEY=""
ENV LLM_REQUEST_TIMEOUT_SECONDS=30
ENV RESUME_EMBEDDINGS_ENABLED=false
ENV FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
ENV ATS_MAX_UPLOAD_MB=10

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /requirements.txt

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

COPY . /app

EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

CMD ["uvicorn", "app.api_server:app", "--host", "0.0.0.0", "--port", "8000"]
