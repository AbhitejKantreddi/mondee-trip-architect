"""Deterministic mock data so the full flow demos with no Groq/Tavily keys.

Values are derived from the request so a keyless demo still looks tailored:
destination, duration, party size, and now local currency all flow through.
NOTE: this is only a FALLBACK. With Groq + Tavily keys set, real mode produces
genuine, locally-researched itineraries for any destination worldwide.
"""
from __future__ import annotations

from typing import Any

from .currency import infer_currency, scale_amount


def _dest(req: dict[str, Any]) -> str:
    return (req.get("destination") or "Lisbon").strip() or "Lisbon"


def _days(req: dict[str, Any]) -> int:
    d = req.get("duration_days")
    try:
        d = int(d)
    except (TypeError, ValueError):
        d = 0
    return d if d and d > 0 else 5


def node1(req: dict[str, Any]) -> dict:
    dest = _dest(req)
    # Respect an explicit currency; otherwise infer the destination's local one.
    currency = (req.get("currency") or "").strip() or infer_currency(dest)
    return {
        "destination": dest,
        "origin": req.get("origin"),
        "duration_days": _days(req),
        "dates": req.get("dates"),
        "budget_total": req.get("budget_total"),
        "currency": currency,
        "party_size": int(req.get("party_size") or 2),
        "interests": req.get("interests") or ["food", "history", "walking"],
        "constraints": req.get("constraints") or [],
    }


def node2(trip: dict) -> dict:
    return {
        "trip_style": "cultural explorer",
        "pace": "balanced",
        "must_haves": ["authentic local food", "walkable historic core", "a scenic viewpoint"],
        "experience_themes": ["food", "history", "neighborhood walks"],
        "budget_tier": "mid",
    }


def node3(trip: dict, profile: dict) -> dict:
    dest = trip["destination"]
    return {
        "stays": [
            {"name": f"Boutique Central {dest}", "area": "Old Town", "budget_tier": "mid",
             "why": "Walkable base near the main sights and food streets.", "url": ""},
            {"name": f"{dest} Riverside Hotel", "area": "Waterfront", "budget_tier": "mid",
             "why": "Great views, easy transit, mid-range value.", "url": ""},
            {"name": f"Casa {dest} Guesthouse", "area": "Historic Quarter", "budget_tier": "budget",
             "why": "Charming, affordable, in the heart of the old streets.", "url": ""},
        ],
        "attractions": [
            {"name": f"{dest} Old Fort / Landmark", "category": "history",
             "why": "Iconic hilltop views over the whole city.", "url": ""},
            {"name": "Old Town Walking Route", "category": "neighborhood",
             "why": "The most atmospheric streets, best on foot.", "url": ""},
            {"name": "Central Bazaar / Market", "category": "food",
             "why": "Local produce and street food under one roof.", "url": ""},
        ],
        "food": [
            {"name": "Traditional Local Eatery", "type": "regional classics", "url": ""},
            {"name": "Riverside / Rooftop Restaurant", "type": "local specialties", "url": ""},
            {"name": "Corner Bakery & Cafe", "type": "breakfast & coffee", "url": ""},
        ],
        "logistics": {
            "best_time": "Shoulder season for mild weather and fewer crowds.",
            "getting_around": "Walkable core plus an affordable metro/tram/auto network.",
            "safety_tips": ["Watch for pickpockets in crowded areas",
                            "Use official taxis or ride apps at night"],
        },
    }


def node4(research: dict, profile: dict, trip: dict) -> dict:
    dest = trip["destination"]
    return {
        "ranked": [
            {"name": "Old Town", "type": "area", "match_score": 90,
             "fits": ["Walkable", "Central to food & history"],
             "tradeoffs": ["Can be busy in peak season"]},
            {"name": f"Boutique Central {dest}", "type": "stay", "match_score": 86,
             "fits": ["Mid budget", "Steps from sights"],
             "tradeoffs": ["Rooms on the smaller side"]},
            {"name": f"{dest} Old Fort / Landmark", "type": "attraction", "match_score": 82,
             "fits": ["History theme", "Best city views"],
             "tradeoffs": ["Uphill walk / queues midday"]},
            {"name": "Central Bazaar / Market", "type": "attraction", "match_score": 78,
             "fits": ["Food theme", "Budget friendly"],
             "tradeoffs": ["Busiest at lunch"]},
        ]
    }


def node5(ranked: dict, trip: dict) -> dict:
    days = trip["duration_days"]
    cur = trip.get("currency") or "USD"
    templates = [
        ("Arrival & Old Town", "Settle in, coffee and pastry at a local cafe.",
         "Self-guided Old Town walking route.", "Dinner at a traditional local eatery.", 85),
        ("History & Views", "Visit the Old Fort / main landmark for panoramic views.",
         "Explore the historic quarter's lanes and shops.", "Sunset viewpoint + local drinks.", 95),
        ("Food & Markets", "Central bazaar / market tasting tour.",
         "Cooking class or food-street crawl.", "Regional specialty dinner.", 110),
        ("Neighborhoods", "Cafe morning, local museum.",
         "Explore a second neighborhood on foot.", "Live music / cultural evening.", 90),
        ("Day trip", "Short train/bus/car to a nearby town or site.",
         "Heritage site + local lunch.", "Return, relaxed dinner near the hotel.", 120),
        ("Leisure & departure", "Relaxed brunch, last-minute shopping.",
         "Scenic stroll.", "Farewell dinner.", 80),
    ]
    itinerary = []
    for i in range(days):
        t = templates[i % len(templates)]
        itinerary.append({
            "day": i + 1, "title": t[0], "morning": t[1],
            "afternoon": t[2], "evening": t[3],
            "est_cost": scale_amount(t[4], cur),
        })
    return {"itinerary": itinerary, "currency": cur}


def node6(itinerary: dict, trip: dict, profile: dict) -> dict:
    dest = trip["destination"]
    cur = trip.get("currency") or "USD"
    days = trip["duration_days"]
    party = trip.get("party_size", 2)
    activities = sum(d.get("est_cost", 0) for d in itinerary.get("itinerary", []))
    lodging = scale_amount(120 * days, cur)
    flights = scale_amount(450 * party, cur)
    food = scale_amount(55 * days * party, cur)
    transit = scale_amount(15 * days, cur)
    total = lodging + flights + activities + food + transit
    return {
        "headline": f"Your {days}-day {dest} adventure, tuned to food, history & walkable charm",
        "why_youll_love_it": (
            f"This plan puts you in the walkable heart of {dest}, balances iconic sights with "
            "local food and quiet neighborhood time, and keeps a comfortable mid-range pace so "
            "you never feel rushed. Every day mixes a marquee experience with room to wander."
        ),
        "budget_breakdown": [
            {"category": "Flights", "amount": flights},
            {"category": "Lodging", "amount": lodging},
            {"category": "Food", "amount": food},
            {"category": "Activities", "amount": activities},
            {"category": "Local transit", "amount": transit},
        ],
        "total_estimate": total,
        "currency": cur,
        "packing_tips": [
            "Comfortable walking shoes for cobbled streets",
            "A light layer for cool evenings",
            "A refillable water bottle",
            "A day bag with a secure zip",
        ],
    }
