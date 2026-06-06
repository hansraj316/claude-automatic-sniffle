"""
Anthropic Client Factory
Centralizes Anthropic client construction with configurable timeout/retries
and provides a thin call wrapper with typed error handling.
"""

import os
from typing import Any, Dict, List, Optional

from anthropic import Anthropic, APIError

# Documented defaults (see .env.example: REQUEST_TIMEOUT, RETRY_ATTEMPTS)
DEFAULT_TIMEOUT = 300
DEFAULT_MAX_RETRIES = 3


def _read_int_env(name: str, default: int) -> int:
    """Read an integer environment variable, falling back to a default."""
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except (TypeError, ValueError):
        return default


def build_client(api_key: Optional[str] = None) -> Anthropic:
    """
    Build an Anthropic client configured from the environment.

    Honors the documented ``REQUEST_TIMEOUT`` and ``RETRY_ATTEMPTS`` settings,
    falling back to sensible defaults (timeout=300s, max_retries=3).
    """
    api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
    timeout = _read_int_env("REQUEST_TIMEOUT", DEFAULT_TIMEOUT)
    max_retries = _read_int_env("RETRY_ATTEMPTS", DEFAULT_MAX_RETRIES)

    return Anthropic(
        api_key=api_key,
        timeout=timeout,
        max_retries=max_retries,
    )


def safe_create(
    client: Anthropic,
    *,
    model: str,
    max_tokens: int,
    system: str,
    messages: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Call ``client.messages.create`` and convert any ``anthropic.APIError`` into
    the project's standard error dict instead of raising.

    Returns a dict with ``status`` of either ``"completed"`` (carrying the
    generated ``text``) or ``"error"`` (carrying an ``error`` message).
    """
    try:
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
        )
        return {
            "status": "completed",
            "text": response.content[0].text,
        }
    except APIError as exc:
        return {
            "status": "error",
            "error": str(exc),
        }
