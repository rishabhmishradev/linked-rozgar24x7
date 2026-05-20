# Resume Builder

Resume Builder is a full-stack application for:

- Parsing resumes and job descriptions (PDF, DOCX, TXT, RTF, MD)
- Matching resume content against JD requirements
- Generating ATS scoring and diagnostics
- Producing AI-assisted resume fixes (Claude Sonnet 4.6)
- Running via Streamlit UI, FastAPI backend, CLI, and React (Vite) frontend
- abc

## Quick Start (5 minutes)

If you want the fastest path:

1. Install Python 3.10+.
2. Install dependencies:

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

3. (Optional, for LLM features) create `.env` in project root and add your key:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key
PARSING_ANTHROPIC_API_KEY=your_parsing_layer_anthropic_api_key
```

4. Launch:

```bash
python quick_start.py
```

## Complete Installation Guide

### 1. Prerequisites

Install these first:

- Python 3.10 or newer
- pip (usually comes with Python)
- Node.js 18+ and npm (for frontend)
- Git

Optional but recommended:

- Conda (if you prefer a conda environment)

### 2. Clone the Repository

```bash
git clone https://github.com/Dailydevloper/Resume-Builder.git
cd Resume-Builder
```

### 3. Create and Activate Python Environment

Use one of the following.

Conda:

```bash
conda create -n ml python=3.10 -y
conda activate ml
```

venv (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

venv (macOS/Linux):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Backend Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 5. Configure Backend Environment Variables

Copy `.env.example` to `.env` in the project root.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS/Linux:

```bash
cp .env.example .env
```

Then edit `.env` with the values below.

Required for LLM analysis and AI fixes:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key
```

Optional but recommended for parsing-layer section extraction:

```env
PARSING_ANTHROPIC_API_KEY=your_parsing_layer_anthropic_api_key
PARSING_CLAUDE_MODEL=claude-sonnet-4-6
```

Optional backend variables:

```env
LLM_REQUEST_TIMEOUT_SECONDS=30
RESUME_EMBEDDINGS_ENABLED=false
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
ATS_MAX_UPLOAD_MB=10
```

Variable notes:

- `ANTHROPIC_API_KEY`: enables Claude-powered recommendations/fixes.
- `PARSING_ANTHROPIC_API_KEY`: optional dedicated Anthropic key used only for parsing section extraction.
- `PARSING_CLAUDE_MODEL`: optional dedicated Claude model override for parsing section extraction.
- `LLM_REQUEST_TIMEOUT_SECONDS`: timeout for LLM requests.
- `RESUME_EMBEDDINGS_ENABLED`: enables sentence-transformer embedding matching.
- `FRONTEND_ORIGINS`: allowed CORS origins for FastAPI.
- `ATS_MAX_UPLOAD_MB`: max file upload size for ATS endpoints.

### 6. Install Frontend Dependencies

```bash
cd frontend
npm install
```

Copy frontend env file:

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS/Linux:

```bash
cp .env.example .env
```

Frontend `.env` defaults:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT_MS=120000
VITE_BACKEND_PROXY_TARGET=http://localhost:8000
```

Go back to project root if needed:

```bash
cd ..
```

## Running the Project

### Option A: Streamlit UI (single app, easiest)

```bash
python -m streamlit run app/web_app.py
```

Or helper scripts:

- Windows: `run_web_ui.bat`
- macOS/Linux: `./run_web_ui.sh`

App URL: `http://localhost:8501`

### Option B: Full stack (FastAPI + React frontend)

Start backend in terminal 1:

```bash
python -m uvicorn app.api_server:app --host 0.0.0.0 --port 8000 --reload
```

Start frontend in terminal 2:

```bash
cd frontend
npm run dev
```

URLs:

- Frontend: `http://localhost:5173`
- FastAPI docs: `http://localhost:8000/docs`

### Option C: CLI usage

```bash
python -m app.cli parse samples/resume_senior_ml_engineer.txt --format summary
python -m app.cli parse-jd samples/jd_senior_ml_engineer.txt --format summary
```

### Option D: LLM quick test

Requires `ANTHROPIC_API_KEY` in `.env`.

```bash
python llm_quick_start.py
```

## Verification and Testing

### Basic validation

```bash
python run_tests.py
```

### Pytest suite

```bash
pytest tests/ -v
```

### Frontend checks

```bash
cd frontend
npm run build
npm run lint
```

## Common Issues

### 1. `ANTHROPIC_API_KEY not found`

- Add `ANTHROPIC_API_KEY` to root `.env`.
- Restart the running app process after updating `.env`.

### 2. CORS errors in frontend

- Ensure backend is running on port `8000`.
- Add your frontend origin to `FRONTEND_ORIGINS` in `.env`.

### 3. Frontend cannot reach API

- Verify `VITE_API_BASE_URL` and `VITE_BACKEND_PROXY_TARGET` in `frontend/.env`.
- Confirm FastAPI is available at `http://localhost:8000`.

### 4. spaCy model missing

```bash
python -m spacy download en_core_web_sm
```

### 5. Import/module issues

- Run commands from project root.
- Ensure your virtual environment is activated.

## Useful Documentation

- [GETTING_STARTED.md](GETTING_STARTED.md)
- [PARSING_GUIDE.md](PARSING_GUIDE.md)
- [WEB_UI_GUIDE.md](WEB_UI_GUIDE.md)
- [LLM_INTEGRATION_GUIDE.md](LLM_INTEGRATION_GUIDE.md)
- [TESTING_GUIDE.md](TESTING_GUIDE.md)
- [DEPLOY_FREE.md](DEPLOY_FREE.md)

## Tech Stack

- Backend: FastAPI, Streamlit, spaCy, sentence-transformers, scikit-learn
- LLM: Anthropic Claude Sonnet via `anthropic` (including parsing-layer section extraction)
- Frontend: React, TypeScript, Vite, Tailwind
- Testing: pytest

## License

Add your preferred license details here.
----------------------------------------------------------------------