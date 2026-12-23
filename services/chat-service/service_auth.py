"""Service-to-service authentication.

Every internal caller (bot-service, web) must send a valid
X-Service-Token header matching one of the tokens configured in
TRUSTED_SERVICE_TOKENS (comma-separated). Requests without a
recognized token are rejected before they reach any route handler,
except for explicitly exempted paths (e.g. /health).
"""
import os

from fastapi import Request
from fastapi.responses import JSONResponse

def _trusted_tokens() -> set[str]:
    # Read on every call (not cached at import time) so tests and
    # config reloads see the current environment, not a stale one
    # captured the first time this module was imported.
    return {
        token for token in os.getenv("TRUSTED_SERVICE_TOKENS", "").split(",") if token
    }


def _is_trusted(request: Request) -> bool:
    token = request.headers.get("x-service-token")
    return bool(token) and token in _trusted_tokens()


def make_service_token_middleware(exempt_paths: frozenset = frozenset({"/health"})):
    """Build a Starlette middleware enforcing the service token.

    Args:
        exempt_paths: Paths that may be called without a service token
            (health checks, and any endpoint meant to be called
            directly by an external party, e.g. a payment webhook).
    """

    async def service_token_middleware(request: Request, call_next):
        if request.url.path not in exempt_paths and not _is_trusted(request):
            return JSONResponse(
                status_code=401,
                content={"detail": "missing or invalid service token"},
            )
        return await call_next(request)

    return service_token_middleware
