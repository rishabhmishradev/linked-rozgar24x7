# Free Hosting Guide (Render)

This project is now configured for a Render-first deployment:
- Backend API: Render Web Service (Python/FastAPI)
- Frontend: Render Static Site (Vite)

## 1. Prerequisites

1. Push this repository to GitHub.
2. Create a Google AI Studio API key.
3. Keep secrets out of source control. Use host environment-variable dashboards.

## 2. Deploy Backend on Render

1. Go to Render and click New +, then Web Service.
2. Connect your GitHub repository and choose this repo.
3. Configure service:
   - Root Directory: repository root
   - Build Command: pip install -r requirements.txt && python -m spacy download en_core_web_sm
   - Start Command: python -m uvicorn app.api_server:app --host 0.0.0.0 --port $PORT
4. Add these environment variables in Render:
   - GOOGLE_API_KEY=your_real_key
   - FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
   - LLM_REQUEST_TIMEOUT_SECONDS=90
5. Deploy the service.
6. Verify backend health route:
   - GET /api/v1/health

Notes:
- The first request after idle may be slower on Render free tier.
- Build includes spaCy model download for parser/LLM flows.

## 3. Deploy Frontend on Render

1. In Render, click New +, then Static Site.
2. Select the same repository.
3. Configure static site:
   - Root Directory: frontend
   - Build Command: npm install --legacy-peer-deps && npm run build
   - Publish Directory: dist
4. Add environment variable in Render:
   - VITE_API_BASE_URL=https://your-backend.onrender.com
5. Deploy.

## 4. Post-Deploy Checks

1. Open frontend URL.
2. Try JD parse.
3. Try ATS analyze with file upload.
4. If browser shows CORS errors, update FRONTEND_ORIGINS in Render and redeploy backend.

## 5. Local-to-Prod Env Mapping

Backend template: [.env.example](.env.example)
Frontend template: [frontend/.env.example](frontend/.env.example)

Use these templates for local development only. Production values must be set in Render dashboards.

## 6. Optional Split Hosting (Vercel + Render)

If you prefer Vercel for frontend:
1. Deploy backend on Render as above.
2. Deploy frontend on Vercel from [frontend](frontend).
3. Set VITE_API_BASE_URL in Vercel to your Render backend URL.
4. Keep FRONTEND_ORIGINS in Render backend updated with your Vercel frontend domain.

## 7. Security Checklist

1. Do not commit real API keys.
2. Rotate keys immediately if a key is ever exposed.
3. Keep .env ignored by git.
4. Use .env.example for shared templates only.
----------------------------------------------------------------------