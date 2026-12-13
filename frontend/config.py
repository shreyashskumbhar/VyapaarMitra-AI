"""
config.py — VyapaarMitra-AI Frontend Configuration

Loads all environment variables required by the frontend.
The API key is never hardcoded, printed, or logged here.
Import API_BASE_URL and HEADERS from this module; never build them elsewhere.
"""

import os
from dotenv import load_dotenv

# Load variables from a .env file if present (ignored in production where
# the variables are set directly in the environment).
load_dotenv()

# ---------------------------------------------------------------------------
# API base URL
# Defaults to the local FastAPI server. Override via VYAPAARMITRA_API_URL
# when deploying or when using the ngrok tunnel.
# ---------------------------------------------------------------------------
API_BASE_URL: str = os.getenv(
    "VYAPAARMITRA_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")  # Ensure no trailing slash so paths like /products work cleanly.

# ---------------------------------------------------------------------------
# API key — read-once at import time, never exposed after this point.
# ---------------------------------------------------------------------------
_api_key: str | None = os.getenv("VYAPAARMITRA_API_KEY")

if not _api_key:
    raise EnvironmentError(
        "VYAPAARMITRA_API_KEY is not set. "
        "Add it to your .env file or set it as an environment variable "
        "before starting the frontend."
    )

# ---------------------------------------------------------------------------
# Pre-built headers dictionary shared by api_client.py.
# Consumers import HEADERS and pass it to requests — they never see the key.
# ---------------------------------------------------------------------------
HEADERS: dict[str, str] = {
    "X-API-Key": _api_key,
    "Content-Type": "application/json",
}

# ---------------------------------------------------------------------------
# Request timeout (seconds).
# Applied to every HTTP call in api_client.py.
# ---------------------------------------------------------------------------
REQUEST_TIMEOUT: int = 10
