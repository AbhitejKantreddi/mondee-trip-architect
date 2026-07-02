"""Tavily web-search tool call — the live 'tool use' for Node 3."""
from __future__ import annotations

import requests

from . import config

TAVILY_URL = "https://api.tavily.com/search"


def search(query: str, *, max_results: int = 5) -> dict:
    """Single Tavily advanced search. Returns the raw JSON dict."""
    if not config.TAVILY_API_KEY:
        raise RuntimeError("TAVILY_API_KEY is not set")

    payload = {
        "api_key": config.TAVILY_API_KEY,
        "query": query,
        "search_depth": "advanced",
        "max_results": max_results,
    }
    resp = requests.post(TAVILY_URL, json=payload, timeout=45)
    if resp.status_code != 200:
        raise RuntimeError(f"Tavily HTTP {resp.status_code}: {resp.text[:500]}")
    return resp.json()


def build_queries(destination: str, themes: list[str], budget_tier: str,
                  trip_style: str, dates: str | None) -> list[str]:
    """Build 2-3 targeted research queries (spec section 7)."""
    theme = (themes[0] if themes else "top").strip()
    date_hint = dates or ""
    return [
        f"best neighborhoods and hotels in {destination} for a {budget_tier} {trip_style} trip",
        f"top {theme} experiences and attractions in {destination}",
        f"local food and getting around in {destination} travel tips {date_hint}".strip(),
    ]


def research(destination: str, themes: list[str], budget_tier: str,
             trip_style: str, dates: str | None) -> str:
    """Run the queries, concatenate results, cap to the payload budget."""
    queries = build_queries(destination, themes, budget_tier, trip_style, dates)
    chunks: list[str] = []
    for q in queries:
        try:
            data = search(q)
        except Exception as e:  # keep going; partial research is still useful
            chunks.append(f"[query failed: {q} -> {e}]")
            continue
        chunks.append(f"### Query: {q}")
        for r in data.get("results", []):
            title = r.get("title", "")
            url = r.get("url", "")
            content = r.get("content", "")
            chunks.append(f"- {title} ({url})\n{content}")
    blob = "\n".join(chunks)
    return blob[: config.TAVILY_PAYLOAD_CAP]
