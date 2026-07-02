"""The six pipeline nodes. Each returns strict JSON per the spec contracts.

If GROQ is unavailable (or a node fails and we're in mock mode) we fall back to
deterministic mock data so the demo never breaks.
"""
from __future__ import annotations

import json
from typing import Any

from . import config, mock, tavily
from .groq_client import chat_json

JSON_RULE = "Return ONLY valid JSON. No prose, no markdown, no code fences."


# --- Node 1: Trip Brief Parser ------------------------------------------
def node1_parse(request: dict[str, Any]) -> dict:
    if config.MOCK_MODE:
        return mock.node1(request)
    system = (
        "You are a travel request parser. " + JSON_RULE + " "
        "Output JSON with exactly these keys: destination (string), origin (string|null), "
        "duration_days (number), dates (string|null), budget_total (number|null), "
        "currency (string), party_size (number), interests (string[]), constraints (string[]). "
        "If the traveler said 'surprise me' pick a strong single destination and set it. "
        "CURRENCY RULE: if the traveler did NOT explicitly specify a currency, infer the "
        "destination's LOCAL currency as a 3-letter ISO code (e.g. India -> INR, Japan -> JPY, "
        "United Kingdom -> GBP, Eurozone countries -> EUR, UAE -> AED, Thailand -> THB, "
        "USA -> USD). Only fall back to the default currency if the destination is unknown. "
        "Infer sensible defaults where other fields are missing."
    )
    user = (
        "Parse this trip request into the JSON schema.\n\n"
        f"Free text: {request.get('free_text') or ''}\n"
        f"Structured hints: {json.dumps({k: v for k, v in request.items() if k != 'free_text'})}\n"
        f"Fallback currency only if destination currency is unknown: {config.DEFAULT_CURRENCY}"
    )
    return chat_json(system, user)


# --- Node 2: Traveler Profile Analyzer ----------------------------------
def node2_profile(trip: dict) -> dict:
    if config.MOCK_MODE:
        return mock.node2(trip)
    system = (
        "You are a traveler-profiling expert. " + JSON_RULE + " "
        "Output JSON with keys: trip_style (string), pace (one of 'relaxed'|'balanced'|'packed'), "
        "must_haves (string[]), experience_themes (string[]), "
        "budget_tier (one of 'budget'|'mid'|'premium'|'luxury'). "
        "Infer budget_tier from budget_total, duration and party_size when possible."
    )
    user = f"Analyze this parsed trip and infer the traveler profile as JSON:\n{json.dumps(trip)}"
    return chat_json(system, user)


# --- Node 3: Live Destination Research (Tavily + Groq) ------------------
def node3_research(trip: dict, profile: dict) -> dict:
    destination = trip.get("destination", "")
    themes = profile.get("experience_themes", [])
    budget_tier = profile.get("budget_tier", "mid")
    trip_style = profile.get("trip_style", "leisure")
    dates = trip.get("dates")

    raw = ""
    if config.TAVILY_API_KEY:
        try:
            raw = tavily.research(destination, themes, budget_tier, trip_style, dates)
        except Exception as e:
            raw = f"[tavily error: {e}]"

    if config.MOCK_MODE or not raw or raw.startswith("[tavily error"):
        # No Groq to structure with (or no research) -> deterministic structure.
        if config.MOCK_MODE:
            return mock.node3(trip, profile)

    system = (
        "You structure raw web-search results into a travel research object. " + JSON_RULE + " "
        "Output JSON with keys: stays (array of {name, area, budget_tier, why, url}), "
        "attractions (array of {name, category, why, url}), food (array of {name, type, url}), "
        "logistics ({best_time, getting_around, safety_tips (string[])}). "
        "Only include REAL, SPECIFICALLY-NAMED places/listings for THIS destination found in "
        "the results (actual hotel names, real neighborhoods, named attractions, named "
        "restaurants). Never output generic placeholders like 'Old Town Hotel' or 'Central "
        "Market' — use the real local names. Discard anything vague or not tied to the "
        "destination. Prefer stays across budget tiers. Keep 'why' short and specific."
    )
    user = (
        f"Destination: {destination}\nThemes: {themes}\nBudget tier: {budget_tier}\n\n"
        f"Raw web results (may be truncated):\n{raw}"
    )
    return chat_json(system, user)


# --- Node 4: Option Scoring & Fit Ranking -------------------------------
def node4_rank(research: dict, profile: dict, trip: dict) -> dict:
    if config.MOCK_MODE:
        return mock.node4(research, profile, trip)
    system = (
        "You are an honest travel option scorer. " + JSON_RULE + " "
        "Output JSON with key 'ranked': array of {name, type (one of 'stay'|'attraction'|'area'), "
        "match_score (number 0-100), fits (string[]), tradeoffs (string[])}. "
        "Score each option against the traveler's budget, pace, and interests. "
        "Be honest, do not inflate. Sort by match_score descending."
    )
    user = (
        f"Traveler profile: {json.dumps(profile)}\n"
        f"Trip constraints: {json.dumps(trip)}\n"
        f"Options to score: {json.dumps(research)}"
    )
    out = chat_json(system, user)
    if isinstance(out, dict) and "ranked" in out:
        out["ranked"] = sorted(
            out["ranked"], key=lambda x: x.get("match_score", 0), reverse=True
        )
    return out


# --- Node 5: Day-by-Day Itinerary Builder -------------------------------
def node5_itinerary(ranked: dict, trip: dict, research: dict) -> dict:
    if config.MOCK_MODE:
        return mock.node5(ranked, trip)
    system = (
        "You are an itinerary architect. " + JSON_RULE + " "
        "Output JSON with keys: itinerary (array of {day (number), title (string), "
        "morning (string), afternoon (string), evening (string), est_cost (number)}), "
        "currency (string). Build exactly duration_days days. Use the ranked shortlist and "
        "research, referencing the REAL named local places, neighborhoods, and dishes for this "
        "destination (not generic labels). Keep a sensible pace. est_cost and currency MUST be "
        "in the trip's local currency (use the trip's currency field) with realistic local prices."
    )
    user = (
        f"Trip: {json.dumps(trip)}\n"
        f"Ranked shortlist: {json.dumps(ranked)}\n"
        f"Research: {json.dumps(research)}"
    )
    out = chat_json(system, user)
    if isinstance(out, dict) and not out.get("currency"):
        out["currency"] = trip.get("currency") or config.DEFAULT_CURRENCY
    return out


# --- Node 6: Trip Brief & Budget Summary --------------------------------
def node6_brief(itinerary: dict, trip: dict, profile: dict) -> dict:
    if config.MOCK_MODE:
        return mock.node6(itinerary, trip, profile)
    system = (
        "You write a warm, confident traveler-facing trip brief. " + JSON_RULE + " "
        "Output JSON with keys: headline (string), why_youll_love_it (string), "
        "budget_breakdown (array of {category, amount (number)}), total_estimate (number), "
        "currency (string), packing_tips (string[]). Tone: spirited and meaningful, not "
        "corporate-dry. All amounts and currency MUST be in the trip's local currency, with "
        "realistic local prices, and consistent with the itinerary costs."
    )
    user = (
        f"Trip: {json.dumps(trip)}\n"
        f"Profile: {json.dumps(profile)}\n"
        f"Itinerary: {json.dumps(itinerary)}"
    )
    out = chat_json(system, user)
    if isinstance(out, dict) and not out.get("currency"):
        out["currency"] = trip.get("currency") or config.DEFAULT_CURRENCY
    return out
