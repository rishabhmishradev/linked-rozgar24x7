# Docker Guide for Resume Builder

This guide covers running Resume Builder using Docker and Docker Compose.

## Prerequisites

- Docker (20.10+)
- Docker Compose (2.0+)
- `.env` file with required environment variables (see setup below)

## Quick Start with Docker Compose

```bash
# 1. Copy and configure environment file
copy .env.docker .env

# Edit .env and add your GOOGLE_API_KEY
# (or leave empty if you don't need LLM features)

# 2. Start all services (Backend + Frontend + Streamlit)
docker-compose up -d

# Services will be available at:
# - FastAPI Backend: http://localhost:8000
# - FastAPI Docs: http://localhost:8000/docs
# - React Frontend: http://localhost:5173
# - Streamlit UI: http://localhost:8501
```

All services support hot-reload for development and can be used as-is for production.

## Docker File Structure

### `Dockerfile` (Backend)
- Python 3.10-slim base image
- Installs all backend dependencies from `requirements.txt`
- Downloads spaCy English model (`en_core_web_sm`)
- Exposes port 8000 for FastAPI
- Includes health check

### `frontend/Dockerfile` (Frontend)
- Multi-stage build
- Node 18-alpine for building
- Builds React/Vite application
- Serves static files on port 5173

### `docker-compose.yml` (All Services)
- Backend service with FastAPI and hot-reload
- Frontend service with Vite dev server (npm run dev)
- Streamlit service for alternative UI
- All volumes mounted for live code changes
- Network bridge for inter-service communication
- Works for both development and production

## Environment Variables

### Required for LLM Features
```env
GOOGLE_API_KEY=your_google_ai_studio_key
```

### Backend Configuration
```env
LLM_REQUEST_TIMEOUT_SECONDS=30
RESUME_EMBEDDINGS_ENABLED=false
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
ATS_MAX_UPLOAD_MB=10
```

### Frontend Configuration
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT_MS=120000
VITE_BACKEND_PROXY_TARGET=http://localhost:8000
```

## Common Commands

### Start all services
```bash
docker-compose up -d
```

### Start specific service
```bash
docker-compose up -d backend
docker-compose up -d frontend
```

### View logs
```bash
docker-compose logs -f
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Stop services
```bash
docker-compose down
```

### Rebuild images
```bash
docker-compose build --no-cache
```

### Access container shell
```bash
docker-compose exec backend bash
docker-compose exec frontend sh
```

## Development Workflow

1. **Native Development (Recommended for better IDE support)**
   ```bash
   # Terminal 1: Backend
   python -m uvicorn app.api_server:app --reload
   
   # Terminal 2: Frontend
   cd frontend && npm run dev
   ```

2. **Docker Development**
   ```bash
   docker-compose up -d
   # Edit code, changes hot-reload automatically
   # All services available immediately
   ```

3. **Production Deployment**
   ```bash
   # Same docker-compose.yml works for production
   # Just disable volume mounts for immutable container
   docker-compose up -d
   ```

## Health Checks

The backend service includes a health check:
```bash
docker-compose ps
```

Check container status - backend should show `(healthy)`.

## Docker-specific Troubleshooting

### Backend cannot connect to frontend origin error
- Ensure `FRONTEND_ORIGINS` includes your frontend URL
- On Windows with Docker Desktop, use `host.docker.internal` if needed

### Frontend API calls fail
- Verify `VITE_API_BASE_URL` matches backend URL
- Check backend is running: `docker-compose ps`
- View logs: `docker-compose logs backend`

### Port conflicts
- Change port mappings in `docker-compose.yml`:
  ```yaml
  ports:
    - "8001:8000"  # Host:Container
  ```

### spaCy model missing
- Model is downloaded during image build
- If missing after container start, rebuild: `docker-compose build --no-cache backend`

## Deployment

### Local Testing
```bash
docker-compose up -d
curl http://localhost:8000/docs
```

### Container Registry (Docker Hub)
```bash
docker build -t yourusername/resume-builder:latest .
docker push yourusername/resume-builder:latest
```

### Docker Swarm or Kubernetes
See main README.md for deployment guides.

## Performance Notes

- First build may take 5-10 minutes (spaCy model download)
- Subsequent builds are cached and faster
- Development mode with hot-reload has slower start but faster iteration
- Production mode is optimized for size and performance

## Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Verify environment: `docker-compose config`
3. Rebuild: `docker-compose build --no-cache`
4. Check main README.md for additional help
