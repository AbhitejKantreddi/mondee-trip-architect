# Mondee AI Trip Architect ✈️

> Built to mirror Mondee's **Abhi** pattern — plan → live search → autonomous ranking → itinerary — demonstrating production agentic AI.

An **autonomous, tool-using AI travel-planning agent**. Describe a trip and a six-step
agent parses your request, infers your travel style, performs **live web research**
(real Tavily tool call), **autonomously scores & ranks** stays and experiences against
your budget, builds a **day-by-day itinerary** with cost estimates, and writes a
traveler-facing **trip brief + budget** — exported as a **branded PDF**. Every step
**streams live** to the browser.

- **Tool use** — Node 3 makes a real Tavily web-search call.
- **Multi-step reasoning** — six chained agent nodes.
- **Autonomous decisions** — the agent scores, ranks, and composes the plan itself.

## Architecture

```
Next.js (App Router, TS, Tailwind)  ──HTTP/SSE──►  FastAPI (Uvicorn)
                                                     ├─ 6-node orchestrator
                                                     ├─ Groq (llama-3.3-70b-versatile)
                                                     ├─ Tavily live web search  (Node 3)
                                                     └─ reportlab PDF export
```

The six nodes: **1** Trip Brief Parser → **2** Traveler Profile Analyzer →
**3** Live Destination Research (Tavily + Groq) → **4** Option Scoring & Fit Ranking →
**5** Day-by-Day Itinerary Builder → **6** Trip Brief & Budget Summary.

> No API keys? The app runs in **mock mode** with deterministic data so the full flow
> still demos. Set `GROQ_API_KEY` + `TAVILY_API_KEY` for real, live output.

## Repo layout

```
backend/    FastAPI app (app/), requirements.txt, .env.example, render.yaml
frontend/   Next.js app (app/, components/, lib/), .env.example
```

## Run locally

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # fill in GROQ_API_KEY + TAVILY_API_KEY (optional; blank = mock mode)
uvicorn app.main:app --reload --port 8000
```

**Frontend**
```bash
cd frontend
npm install
cp .env.example .env        # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev                 # http://localhost:3000
```

## Deploy

### Backend → Render (free)
- New **Web Service** → connect repo → **Root Directory: `backend`**
- Build: `pip install -r requirements.txt`
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Env: `GROQ_API_KEY`, `GROQ_MODEL=llama-3.3-70b-versatile`, `TAVILY_API_KEY`,
  `FRONTEND_ORIGINS=https://<your-vercel-app>.vercel.app`, `DEFAULT_CURRENCY=USD`
- (Or use the included `render.yaml` blueprint.)
- Free tier sleeps after 15 min (~50s cold start) — **warm it before demoing**.

### Frontend → Vercel (free)
- Import repo → **Root Directory: `frontend`** → framework Next.js
- Env: `NEXT_PUBLIC_API_URL=https://<your-render-service>.onrender.com`
- After deploy, set the backend's `FRONTEND_ORIGINS` to the exact Vercel URL and
  redeploy the backend.

> **Never commit real keys.** Keep them out of `.env.example` (blank values) —
> GitHub push-protection blocks real keys. Put real values only in `.env` (gitignored)
> and in the host's env settings.

## API

| Method & path | Purpose |
|---|---|
| `GET /` | Health: `{status, mock_mode, groq, tavily, model}` |
| `POST /api/plan-trip` | Create a run, start the pipeline in a background thread → `{run_id}` |
| `GET /api/run-stream/{run_id}` | SSE stream of live node status; emits a `done` event |
| `GET /api/run-result/{run_id}` | Full results JSON incl. `error` field |
| `POST /api/generate-pdf` | Branded itinerary/brief PDF via reportlab |

## Groq notes (baked in)
JSON mode (`response_format: json_object`, prompts say "Return ONLY valid JSON"),
`max_tokens=4096` (TPM-safe), `temperature=0.3`, exponential-backoff retries on
429/413/5xx honoring `Retry-After`, and robust JSON parsing (fence-strip + first
`{...}`/`[...]` extraction). Switch `GROQ_MODEL=llama-3.1-8b-instant` if you hit the
free-tier 12k TPM ceiling.

---
*A Mondee-themed job-application demo. Not an official Mondee product; it evokes the
public brand direction (colors, motif, tone) and does not reproduce trademarked assets.*
