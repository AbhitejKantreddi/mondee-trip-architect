"""Central configuration read from environment variables."""
import os

# Load backend/.env automatically for local development (no-op if the file or
# python-dotenv is absent — hosts like Render inject env vars directly).
try:
    from dotenv import load_dotenv

    _ENV_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    load_dotenv(_ENV_PATH)
except Exception:
    pass

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()
GROQ_BASE = os.getenv("GROQ_BASE", "https://api.groq.com/openai/v1").strip()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "").strip()

DEFAULT_CURRENCY = os.getenv("DEFAULT_CURRENCY", "USD").strip()

# Comma-separated allowed origins for CORS. Falls back to "*" only if unset.
FRONTEND_ORIGINS = os.getenv("FRONTEND_ORIGINS", "").strip()

# Mock mode is active whenever we have no Groq key. The whole flow still demos
# with deterministic data so nothing ever hard-crashes in front of an audience.
MOCK_MODE = not bool(GROQ_API_KEY)

# Cap on the Tavily payload handed to Groq (TPM survival, see spec section 6/7).
TAVILY_PAYLOAD_CAP = 14000


def health_dict() -> dict:
    return {
        "status": "ok",
        "mock_mode": MOCK_MODE,
        "groq": bool(GROQ_API_KEY),
        "tavily": bool(TAVILY_API_KEY),
        "model": GROQ_MODEL,
    }
