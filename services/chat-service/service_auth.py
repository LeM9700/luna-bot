"""Service-to-service authentication.

Every internal caller (bot-service, web, and for some services another
microservice) must send a valid X-Service-Token header matching one of
the tokens configured in TRUSTED_SERVICE_TOKENS (comma-separated).
Requests without a recognized token are rejected before they reach any
route handler, except for explicitly exempted paths (e.g. /health).

The service refuses to start if TRUSTED_SERVICE_TOKENS is missing or
still holds a placeholder value, so a misconfigured deployment fails
loudly instead of running with authentication effectively disabled.
"""
import hmac
import os

from fastapi import Request
from fastapi.responses import JSONResponse

_PLACEHOLDER_PREFIX = "change-me"


def _configured_tokens() -> tuple[str, ...]:
    raw = os.getenv("TRUSTED_SERVICE_TOKENS", "")
    return tuple(token for token in raw.split(",") if token)


def assert_tokens_configured() -> None:
    """Fail fast at startup if no real service token is configured."""
    tokens = _configured_tokens()
    if not tokens:
        raise RuntimeError(
            "TRUSTED_SERVICE_TOKENS must be set to at least one real "
            "token; refusing to start without service-to-service auth."
        )
    for token in tokens:
        if token.startswith(_PLACEHOLDER_PREFIX):
            raise RuntimeError(
                f"TRUSTED_SERVICE_TOKENS contains a placeholder value "
                f"({token!r}); replace it with a real secret before starting."
            )


assert_tokens_configured()


def _is_trusted(request: Request) -> bool:
    token = request.headers.get("x-service-token", "")
    if not token:
        return False
    # Constant-time comparison: a regular == would let an attacker
    # measure how many leading characters of a guess are correct.
    return any(
        hmac.compare_digest(token, candidate) for candidate in _configured_tokens()
    )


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
