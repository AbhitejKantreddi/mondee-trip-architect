"""In-process orchestrator that runs the six nodes sequentially.

Each node updates the shared Run object so the SSE endpoint can stream progress.
On any node error we surface the real error text and mark the run failed.
"""
from __future__ import annotations

import traceback

from . import nodes
from .store import Run


def run_pipeline(run: Run) -> None:
    req = run.request
    try:
        # Node 1
        run.start_step(0)
        trip = nodes.node1_parse(req)
        run.results["trip"] = trip
        run.complete_step(0, f"Parsed: {trip.get('destination')} · {trip.get('duration_days')}d")

        # Node 2
        run.start_step(1)
        profile = nodes.node2_profile(trip)
        run.results["profile"] = profile
        run.complete_step(1, f"{profile.get('trip_style')} · {profile.get('budget_tier')} tier")

        # Node 3 (Tavily + Groq)
        run.start_step(2)
        research = nodes.node3_research(trip, profile)
        run.results["research"] = research
        run.complete_step(
            2,
            f"{len(research.get('stays', []))} stays · "
            f"{len(research.get('attractions', []))} attractions",
        )

        # Node 4
        run.start_step(3)
        ranked = nodes.node4_rank(research, profile, trip)
        run.results["ranked"] = ranked
        top = ranked.get("ranked", [])
        best = f"{top[0]['name']} ({top[0]['match_score']}%)" if top else "n/a"
        run.complete_step(3, f"Top match: {best}")

        # Node 5
        run.start_step(4)
        itinerary = nodes.node5_itinerary(ranked, trip, research)
        run.results["itinerary"] = itinerary
        run.complete_step(4, f"{len(itinerary.get('itinerary', []))} days planned")

        # Node 6
        run.start_step(5)
        brief = nodes.node6_brief(itinerary, trip, profile)
        run.results["brief"] = brief
        run.complete_step(
            5, f"Est. total: {brief.get('total_estimate')} {brief.get('currency')}"
        )

        run.finish()
    except Exception as e:  # surface the real error text (spec requirement)
        err = f"{type(e).__name__}: {e}"
        # find the first non-done step to mark as errored
        idx = next((s["index"] for s in run.steps if s["status"] in ("running", "pending")), 0)
        run.fail_step(idx, err)
        # keep a compact trace in the run for debugging
        run.results["_traceback"] = traceback.format_exc()[-1500:]
