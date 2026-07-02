"""FastAPI application: health, plan-trip, SSE progress, results, PDF."""
from __future__ import annotations

import asyncio
import json
import threading
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field

from . import config
from .pdf import build_pdf
from .pipeline import run_pipeline
from .store import store

app = FastAPI(title="Mondee AI Trip Architect", version="1.0.0")

# --- CORS ---------------------------------------------------------------
if config.FRONTEND_ORIGINS:
    origins = [o.strip() for o in config.FRONTEND_ORIGINS.split(",") if o.strip()]
else:
    origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Schemas ------------------------------------------------------------
class TripRequest(BaseModel):
    free_text: str | None = Field(default=None)
    origin: str | None = None
    destination: str | None = None  # empty / "surprise me" allowed
    dates: str | None = None
    duration_days: int | None = None
    budget_total: float | None = None
    currency: str | None = None
    party_size: int | None = None
    interests: list[str] | None = None
    constraints: list[str] | None = None


# --- Endpoints ----------------------------------------------------------
@app.get("/")
def health() -> dict[str, Any]:
    return config.health_dict()


@app.post("/api/plan-trip")
def plan_trip(req: TripRequest) -> dict[str, str]:
    run_id = uuid.uuid4().hex[:12]
    run = store.create(run_id, req.model_dump())
    t = threading.Thread(target=run_pipeline, args=(run,), daemon=True)
    t.start()
    return {"run_id": run_id}


@app.get("/api/run-result/{run_id}")
def run_result(run_id: str) -> dict[str, Any]:
    run = store.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    return run.snapshot()


@app.get("/api/run-stream/{run_id}")
async def run_stream(run_id: str) -> StreamingResponse:
    run = store.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")

    async def event_gen():
        last = None
        # stream until terminal status, then emit a final "done" event
        while True:
            snap = run.snapshot()
            payload = {
                "status": snap["status"],
                "error": snap["error"],
                "steps": snap["steps"],
            }
            serialized = json.dumps(payload)
            if serialized != last:
                yield f"event: progress\ndata: {serialized}\n\n"
                last = serialized
            if snap["status"] in ("completed", "failed"):
                done = json.dumps({"status": snap["status"], "error": snap["error"]})
                yield f"event: done\ndata: {done}\n\n"
                break
            await asyncio.sleep(0.5)

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


class PdfRequest(BaseModel):
    run_id: str


@app.post("/api/generate-pdf")
def generate_pdf(req: PdfRequest) -> Response:
    run = store.get(req.run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    snap = run.snapshot()
    if not snap["results"]:
        raise HTTPException(status_code=400, detail="run has no results yet")
    pdf_bytes = build_pdf(snap["results"])
    dest = (snap["results"].get("trip", {}) or {}).get("destination", "trip")
    safe = "".join(c for c in str(dest) if c.isalnum() or c in "-_") or "trip"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="mondee-{safe}-itinerary.pdf"'
        },
    )
