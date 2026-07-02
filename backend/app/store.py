"""In-memory run store with the six-step progress model."""
from __future__ import annotations

import threading
import time
from typing import Any

STEP_NODES = [
    "Trip Brief Parser",
    "Traveler Profile Analyzer",
    "Live Destination Research",
    "Option Scoring & Fit Ranking",
    "Day-by-Day Itinerary Builder",
    "Trip Brief & Budget Summary",
]


class Run:
    def __init__(self, run_id: str, request: dict[str, Any]):
        self.run_id = run_id
        self.request = request
        self.status = "running"  # running | completed | failed
        self.error: str | None = None
        self.created_at = time.time()
        self.steps = [
            {"index": i, "name": name, "status": "pending", "detail": None}
            for i, name in enumerate(STEP_NODES)
        ]
        self.results: dict[str, Any] = {}
        self._lock = threading.Lock()

    # --- step mutations -------------------------------------------------
    def start_step(self, i: int):
        with self._lock:
            self.steps[i]["status"] = "running"

    def complete_step(self, i: int, detail: str | None = None):
        with self._lock:
            self.steps[i]["status"] = "done"
            if detail:
                self.steps[i]["detail"] = detail

    def fail_step(self, i: int, error: str):
        with self._lock:
            self.steps[i]["status"] = "error"
            self.steps[i]["detail"] = error
            self.status = "failed"
            self.error = error

    def finish(self):
        with self._lock:
            if self.status != "failed":
                self.status = "completed"

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "run_id": self.run_id,
                "status": self.status,
                "error": self.error,
                "steps": [dict(s) for s in self.steps],
                "results": self.results,
                "request": self.request,
            }


class RunStore:
    def __init__(self):
        self._runs: dict[str, Run] = {}
        self._lock = threading.Lock()

    def create(self, run_id: str, request: dict[str, Any]) -> Run:
        run = Run(run_id, request)
        with self._lock:
            self._runs[run_id] = run
        return run

    def get(self, run_id: str) -> Run | None:
        with self._lock:
            return self._runs.get(run_id)


store = RunStore()
