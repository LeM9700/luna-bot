"""Verify chat-service authenticates to memory-service and
personality-service with its own token on every outgoing call.
"""
import os

os.environ.setdefault("CHAT_SERVICE_TOKEN", "test-chat-token")

import respx  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from httpx import Response  # noqa: E402

import main  # noqa: E402

client = TestClient(main.app, raise_server_exceptions=False)

MEMORY_URL = os.environ["MEMORY_SERVICE_URL"]
PERSONA_URL = os.environ["PERSONALITY_SERVICE_URL"]


def _expected_headers(request):
    assert request.headers.get("x-service-token") == "test-chat-token"
    return request


@respx.mock(assert_all_mocked=True, assert_all_called=True)
def test_chat_sends_its_own_token_on_every_outgoing_call(respx_mock):
    respx_mock.post(f"{MEMORY_URL}/users/ensure").mock(
        side_effect=lambda r: Response(200, json={}) if _expected_headers(r) else None
    )
    respx_mock.post(f"{MEMORY_URL}/memories/search").mock(
        side_effect=lambda r: Response(200, json={"memories": []}) if _expected_headers(r) else None
    )
    respx_mock.get(f"{PERSONA_URL}/companions/luna").mock(
        side_effect=lambda r: Response(200, json={"system": "You are Luna.", "name": "Luna"})
        if _expected_headers(r) else None
    )
    respx_mock.get(url__regex=rf"{PERSONA_URL}/context/.*").mock(
        side_effect=lambda r: Response(200, json={"context": ""}) if _expected_headers(r) else None
    )
    respx_mock.post(f"{MEMORY_URL}/memories/save").mock(
        side_effect=lambda r: Response(200, json={}) if _expected_headers(r) else None
    )
    respx_mock.post(url__regex=rf"{PERSONA_URL}/state/.*/update").mock(
        side_effect=lambda r: Response(200, json={}) if _expected_headers(r) else None
    )

    class FakeLLM:
        def invoke(self, messages):
            return type("FakeReply", (), {"content": "mocked reply"})()

    main.llm = FakeLLM()

    resp = client.post(
        "/chat",
        json={
            "user_id": "u1",
            "username": "u",
            "companion_id": "luna",
            "message": "hi",
            "public_key": "k",
        },
        headers={"X-Service-Token": "test-bot-token"},
    )
    assert resp.status_code == 200
    assert resp.json()["reply"] == "mocked reply"
