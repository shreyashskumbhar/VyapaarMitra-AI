"""
auth.py — VyapaarMitra-AI JWT Token Endpoint

Provides POST /auth/token for IBM watsonx Orchestrate embedded-chat
identity verification.

The endpoint is protected by its own X-API-Key guard that reads from
the same VYAPAARMITRA_API_KEY environment variable as main.py.
This avoids a circular import (main imports auth, auth would import main).

The private key is never hardcoded or logged — it is read from the
filesystem path specified in VYAPAARMITRA_PRIVATE_KEY_PATH.
"""

import os
import uuid
from datetime import datetime, timezone, timedelta

import jwt
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import APIKeyHeader


# ---------------------------------------------------------------------------
# API-key guard — mirrors main.py without importing from it
# ---------------------------------------------------------------------------

_API_KEY = os.getenv("VYAPAARMITRA_API_KEY")
_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def _verify_api_key(api_key: str = Depends(_api_key_header)) -> str:
    if not _API_KEY or api_key != _API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key",
        )
    return api_key


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

router = APIRouter(prefix="/auth", tags=["Authentication"])



# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Path to the RS256 private key PEM file.
# Default matches the documented key location; override via env var.
_DEFAULT_KEY_PATH = os.path.expanduser(
    "~/Documents/VyapaarMitra-AI-keys/chat_identity_private.pem"
)
PRIVATE_KEY_PATH: str = os.getenv(
    "VYAPAARMITRA_PRIVATE_KEY_PATH",
    _DEFAULT_KEY_PATH,
)

# Token lifetime in seconds (10 minutes).
TOKEN_LIFETIME_SECONDS = 600


def _load_private_key() -> str:
    """
    Read the RS256 private key from the configured PEM file path.

    Raises HTTPException 500 if the file is missing or unreadable.
    The key content is never logged or included in error messages.
    """
    if not os.path.isfile(PRIVATE_KEY_PATH):
        raise HTTPException(
            status_code=500,
            detail=(
                "JWT private key file not found. "
                "Set VYAPAARMITRA_PRIVATE_KEY_PATH to the correct path."
            ),
        )
    try:
        with open(PRIVATE_KEY_PATH, "r") as fh:
            return fh.read()
    except OSError as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not read JWT private key file: {exc.strerror}",
        )


# ---------------------------------------------------------------------------
# Endpoint
# ---------------------------------------------------------------------------

@router.post(
    "/token",
    summary="Generate IBM watsonx Orchestrate identity JWT",
    description=(
        "Mints an RS256-signed JWT for use with the IBM watsonx Orchestrate "
        "embedded chat widget. Requires a valid X-API-Key header. "
        "The token expires in 10 minutes."
    ),
)
def generate_token(
    _: str = Depends(_verify_api_key),
) -> dict:
    """
    Returns:
        {
          "token":      "<RS256 JWT string>",
          "expires_in": 600
        }
    """
    private_key = _load_private_key()

    now = datetime.now(tz=timezone.utc)
    exp = now + timedelta(seconds=TOKEN_LIFETIME_SECONDS)

    payload = {
        "sub": str(uuid.uuid4()),   # Unique subject per token
        "iat": now,
        "exp": exp,
    }

    try:
        token = jwt.encode(payload, private_key, algorithm="RS256")
    except Exception as exc:
        # Do not propagate internal key details in the error response.
        raise HTTPException(
            status_code=500,
            detail=f"Token generation failed: {type(exc).__name__}",
        )

    return {
        "token":      token,
        "expires_in": TOKEN_LIFETIME_SECONDS,
    }
