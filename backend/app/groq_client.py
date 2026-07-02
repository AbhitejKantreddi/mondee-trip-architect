"""Thin Groq wrapper that always returns parsed JSON.

Implements every hard-won gotcha from the build spec (section 6):
- OpenAI-compatible endpoint + Bearer auth
- JSON mode via response_format json_object (prompts must contain "json")
- max_tokens capped at 4096 to stay under the 12k TPM free-tier budget
- temperature 0.3 for stable structured output
- exponential backoff retries on 429/413/5xx honoring Retry-After
- robust JSON parsing: strip ```json fences, extract first {...}/[...]
- clear errors that include the response body text
"""
from __future__ import annotations

import json
import re
import time
from typing import Any

import requests

from . import config


class GroqError(RuntimeError):
    """Raised when Groq returns a non-200 after retries, with body text."""


_RETRYABLE = {429, 413, 500, 502, 503, 504}


def _extract_json(text: str) -> Any:
    """Best-effort parse: direct, then fenced, then first bracketed block."""
    text = (text or "").strip()
    try:
        return json.loads(text)
    except Exception:
        pass

    # Strip ```json ... ``` or ``` ... ``` fences.
    fenced = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE).strip()
    try:
        return json.loads(fenced)
    except Exception:
        pass

    # Extract the first {...} or [...] block.
    for open_c, close_c in (("{", "}"), ("[", "]")):
        start = fenced.find(open_c)
        end = fenced.rfind(close_c)
        if start != -1 and end != -1 and end > start:
            candidate = fenced[start : end + 1]
            try:
                return json.loads(candidate)
            except Exception:
                continue

    raise GroqError(f"Could not parse JSON from Groq response: {text[:500]}")


def chat_json(
    system: str,
    user: str,
    *,
    model: str | None = None,
    max_tokens: int = 4096,
    temperature: float = 0.3,
    max_retries: int = 4,
) -> Any:
    """Call Groq chat completions in JSON mode and return parsed JSON.

    The system prompt MUST mention the word "json" (Groq JSON-mode requirement);
    all node prompts in this project already say "Return ONLY valid JSON".
    """
    if not config.GROQ_API_KEY:
        raise GroqError("GROQ_API_KEY is not set")

    url = f"{config.GROQ_BASE}/chat/completions"
    headers = {
        "Authorization": f"Bearer {config.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model or config.GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "response_format": {"type": "json_object"},
        "max_tokens": max_tokens,
        "temperature": temperature,
    }

    last_err = None
    for attempt in range(max_retries + 1):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=90)
        except requests.RequestException as e:
            last_err = GroqError(f"Network error calling Groq: {e}")
            time.sleep(min(2 ** attempt, 30))
            continue

        if resp.status_code == 200:
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            return _extract_json(content)

        # Retryable statuses -> exponential backoff honoring Retry-After.
        if resp.status_code in _RETRYABLE and attempt < max_retries:
            retry_after = resp.headers.get("Retry-After")
            if retry_after:
                try:
                    delay = float(retry_after)
                except ValueError:
                    delay = 2 ** attempt
            else:
                delay = 2 ** attempt
            time.sleep(min(delay, 30))
            last_err = GroqError(
                f"Groq HTTP {resp.status_code}: {resp.text[:500]}"
            )
            continue

        # Non-retryable or out of retries -> raise with body text.
        raise GroqError(f"Groq HTTP {resp.status_code}: {resp.text[:1000]}")

    raise last_err or GroqError("Groq call failed after retries")
