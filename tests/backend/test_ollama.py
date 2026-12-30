"""Test the AI endpoints without a running Ollama server."""

import json

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.app.core.dependencies import get_current_user
from backend.app.main import app
from backend.app.services.ollama_service import (
    AISettings,
    get_ai_settings,
    get_transport,
)

MODEL = "qwen2.5:1.5b"


@pytest.fixture
def client(monkeypatch):
    """Create an isolated AI test client."""

    settings = AISettings(
        _env_file=None,
        LLM_PROVIDER="ollama",
        LLM_MODEL=MODEL,
        OLLAMA_BASE_URL="http://test.invalid",
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_ai_settings,
        lambda: settings,
    )

    with TestClient(app) as test_client:
        yield test_client


def mock_ai(monkeypatch, handler):
    """Mock authentication and Ollama communication."""

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: object(),
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_transport,
        lambda: httpx.MockTransport(handler),
    )


def test_auth_required(client):
    """Reject unauthenticated requests."""

    assert client.get("/ai/health").status_code == 401

    response = client.post(
        "/ai/generate",
        json={"evidence": "test"},
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    ("installed", "expected"),
    [
        (True, 200),
        (False, 503),
    ],
)
def test_health(client, monkeypatch, installed, expected):
    """Check available and missing models."""

    def handler(request):
        assert request.url.path == "/api/tags"

        models = [{"name": MODEL}] if installed else []

        return httpx.Response(
            200,
            json={"models": models},
        )

    mock_ai(monkeypatch, handler)

    response = client.get("/ai/health")

    assert response.status_code == expected

    if installed:
        assert response.json() == {
            "status": "ready",
            "model": MODEL,
        }


def test_generate(client, monkeypatch):
    """Verify successful evidence generation."""

    def handler(request):
        assert request.url.path == "/api/chat"

        body = json.loads(request.content)

        assert body["model"] == MODEL
        assert body["stream"] is False

        assert body["messages"][1]["content"] == "New domain"

        return httpx.Response(
            200,
            json={
                "done": True,
                "message": {
                    "content": "Review.",
                },
            },
        )

    mock_ai(monkeypatch, handler)

    response = client.post(
        "/ai/generate",
        json={"evidence": "New domain"},
    )

    assert response.status_code == 200

    assert response.json() == {
        "model": MODEL,
        "answer": "Review.",
    }


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "x" * 2001,
    ],
)
def test_invalid_evidence(client, monkeypatch, value):
    """Reject invalid evidence before calling Ollama."""

    mock_ai(
        monkeypatch,
        lambda request: pytest.fail("Unexpected Ollama call"),
    )

    response = client.post(
        "/ai/generate",
        json={"evidence": value},
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("failure", "expected"),
    [
        ("timeout", 504),
        ("offline", 503),
        ("missing", 503),
        ("invalid", 502),
        ("empty", 502),
    ],
)
def test_generation_failures(
    client,
    monkeypatch,
    failure,
    expected,
):
    """Verify Ollama failure handling."""

    def handler(request):
        if failure == "timeout":
            raise httpx.ReadTimeout("timeout")

        if failure == "offline":
            raise httpx.ConnectError("offline")

        if failure == "missing":
            return httpx.Response(404)

        if failure == "invalid":
            return httpx.Response(
                200,
                text="bad JSON",
            )

        return httpx.Response(
            200,
            json={
                "done": True,
                "message": {
                    "content": "",
                },
            },
        )

    mock_ai(monkeypatch, handler)

    response = client.post(
        "/ai/generate",
        json={"evidence": "test"},
    )

    assert response.status_code == expected
