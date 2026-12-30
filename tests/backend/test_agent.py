"""API tests for the PhishGuard response agent."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app.core.dependencies import get_current_user
from backend.app.database.session import get_db
from backend.app.main import app
from backend.app.services import agent_service


@pytest.fixture
def database():
    """Create an isolated database mock."""

    return MagicMock()


@pytest.fixture
def client(monkeypatch, database):
    """Create an authenticated SOC analyst client."""

    user = SimpleNamespace(
        id=1,
        username="analyst",
        role="analyst",
        is_active=True,
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: user,
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db,
        lambda: database,
    )

    with TestClient(app) as test_client:
        yield test_client


def test_proposal_requires_authentication():
    """Unauthenticated users cannot propose actions."""

    with TestClient(app) as anonymous:
        response = anonymous.post("/actions/2/propose")

    assert response.status_code == 401


def test_trace_requires_authentication():
    """Agent investigation traces require authentication."""

    with TestClient(app) as anonymous:
        response = anonymous.get(f"/agent/runs/{uuid4()}")

    assert response.status_code == 401


@pytest.mark.parametrize("report_id", [0, -1, -100])
def test_invalid_report_id(client, report_id):
    """Reject invalid report identifiers."""

    response = client.post(f"/actions/{report_id}/propose")

    assert response.status_code == 422


def test_invalid_run_id(client):
    """Reject malformed investigation identifiers."""

    response = client.get("/agent/runs/invalid-id")

    assert response.status_code == 422


def test_missing_report(client, database):
    """Return 404 when a report does not exist."""

    database.get.return_value = None

    response = client.post("/actions/999999/propose")

    assert response.status_code == 404

    database.add.assert_not_called()
    database.commit.assert_not_called()


@pytest.mark.parametrize("report_status", ["closed", "resolved"])
def test_completed_reports_rejected(
    client,
    database,
    report_status,
):
    """Completed reports cannot receive new proposals."""

    database.get.return_value = SimpleNamespace(
        id=2,
        status=report_status,
    )

    response = client.post("/actions/2/propose")

    assert response.status_code == 409

    database.add.assert_not_called()
    database.commit.assert_not_called()


def test_missing_agent_trace(client, database):
    """Return 404 for unavailable investigation traces."""

    database.scalar.return_value = None

    response = client.get(f"/agent/runs/{uuid4()}")

    assert response.status_code == 404


def test_agent_failure(client, database, monkeypatch):
    """Failed investigations must not create actions."""

    database.get.return_value = SimpleNamespace(
        id=2,
        status="new",
    )

    investigation = AsyncMock(
        return_value={
            "run_id": str(uuid4()),
            "report_id": 2,
            "status": "failed",
            "error": "Investigation timeout.",
            "recommendations": [],
        }
    )

    monkeypatch.setattr(
        agent_service,
        "run_investigation",
        investigation,
    )

    response = client.post("/actions/2/propose")

    assert response.status_code == 503

    database.add.assert_not_called()
    database.commit.assert_not_called()


def test_no_action_required(client, database, monkeypatch):
    """Benign investigations must return no proposals."""

    report = SimpleNamespace(
        id=1,
        status="new",
    )

    database.get.return_value = report
    database.scalar.return_value = report

    investigation = AsyncMock(
        return_value={
            "run_id": str(uuid4()),
            "report_id": 1,
            "model": "qwen2.5:1.5b",
            "status": "no_action_required",
            "duration_seconds": 1.25,
            "tool_call_count": 4,
            "trace": [
                {
                    "tool": name,
                    "input": {},
                    "status": "ok",
                    "output": {},
                }
                for name in (
                    "get_report",
                    "lookup_indicator",
                    "find_campaign",
                    "search_playbook",
                )
            ],
            "recommendations": [],
            "evidence": {},
            "requires_approval": False,
            "is_simulated": True,
            "error": None,
        }
    )

    monkeypatch.setattr(
        agent_service,
        "run_investigation",
        investigation,
    )

    response = client.post("/actions/1/propose")

    assert response.status_code == 200

    data = response.json()

    assert data["actions"] == []
    assert data["recommendations"] == []
    assert data["requires_approval"] is False
    assert data["is_simulated"] is True

    database.add.assert_not_called()
