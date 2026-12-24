"""Verify the service-token middleware: /health is open, everything
else requires a valid X-Service-Token header.
"""
import os

os.environ["TRUSTED_SERVICE_TOKENS"] = "test-bot-token,test-web-token"

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
import service_auth  # noqa: E402

client = TestClient(main.app, raise_server_exceptions=False)


def test_health_does_not_require_a_token():
    resp = client.get("/health")
    assert resp.status_code == 200


def test_protected_route_rejects_missing_token():
    resp = client.post("/chat", json={
        "user_id": "u1", "username": "u", "companion_id": "luna",
        "message": "hi", "public_key": "k",
    })
    assert resp.status_code == 401


def test_protected_route_accepts_trusted_token():
    resp = client.post(
        "/chat",
        json={"user_id": "u1", "username": "u", "companion_id": "luna",
              "message": "hi", "public_key": "k"},
        headers={"X-Service-Token": "test-bot-token"},
    )
    assert resp.status_code != 401


def test_startup_rejects_empty_token_list(monkeypatch):
    monkeypatch.setenv("TRUSTED_SERVICE_TOKENS", "")
    try:
        service_auth.assert_tokens_configured()
        assert False, "expected RuntimeError for an empty token list"
    except RuntimeError:
        pass


def test_startup_rejects_placeholder_token(monkeypatch):
    monkeypatch.setenv("TRUSTED_SERVICE_TOKENS", "change-me-bot-service-token")
    try:
        service_auth.assert_tokens_configured()
        assert False, "expected RuntimeError for a placeholder token"
    except RuntimeError:
        pass
