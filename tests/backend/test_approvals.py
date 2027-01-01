"""SOC lead approval and audit trail tests."""

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from backend.app.core.dependencies import get_current_user
from backend.app.database.session import get_db
from backend.app.main import app
from backend.app.models.action import Action
from backend.app.models.audit_log import AuditLog
from backend.app.models.campaign import Campaign


@pytest.fixture
def database():
    """Provide an isolated database session."""

    return MagicMock()


@pytest.fixture
def client(database, monkeypatch):
    """Provide a test client with an isolated database."""

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db,
        lambda: database,
    )

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def analyst(monkeypatch):
    """Authenticate as an SOC analyst."""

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

    return user


@pytest.fixture
def lead(monkeypatch):
    """Authenticate as an SOC lead."""

    user = SimpleNamespace(
        id=2,
        username="lead",
        role="soc_lead",
        is_active=True,
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: user,
    )

    return user


@pytest.fixture
def pending_action():
    """Create a simulated pending proposal."""

    return Action(
        id=1,
        report_id=2,
        campaign_id=1,
        proposed_by=1,
        reviewed_by=None,
        action_type="purge",
        target="<report-0002@mail.example>",
        rationale="Confirmed blocklisted attachment.",
        evidence={"report_id": 2},
        citations=[
            {"chunk_id": "PB-07"},
            {"chunk_id": "PB-08"},
        ],
        status="pending",
        is_simulated=True,
        proposed_at=datetime.now(UTC),
        reviewed_at=None,
        review_comment=None,
    )


@pytest.mark.parametrize(
    "endpoint",
    ["approve", "reject"],
)
def test_unauthenticated_review(client, endpoint):
    """Unauthenticated requests must return HTTP 401."""

    response = client.post(
        f"/actions/1/{endpoint}",
        json={"comment": "Review request"},
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "endpoint",
    ["approve", "reject"],
)
def test_analyst_forbidden(
    client,
    analyst,
    database,
    endpoint,
):
    """AC-04: analysts must receive HTTP 403."""

    response = client.post(
        f"/actions/1/{endpoint}",
        json={"comment": "Unauthorised review"},
    )

    assert response.status_code == 403

    database.add.assert_not_called()
    database.commit.assert_not_called()


def test_analyst_cannot_access_approval_queue(
    client,
    analyst,
):
    """Approval queue is restricted to SOC leads."""

    response = client.get("/actions")

    assert response.status_code == 403


def test_unauthenticated_approval_queue(client):
    """Approval queue requires authentication."""

    response = client.get("/actions")

    assert response.status_code == 401


def test_lead_lists_pending_actions(
    client,
    lead,
    database,
    pending_action,
):
    """SOC leads can retrieve pending proposals."""

    database.scalar.return_value = 1

    database.scalars.return_value.all.return_value = [
        pending_action,
    ]

    response = client.get("/actions?status=pending")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["status"] == "pending"


def test_approve_action(
    client,
    lead,
    database,
    pending_action,
):
    """Approval must persist an action and campaign audit."""

    campaign = Campaign(
        id=1,
        campaign_id="CMP-001",
        status="open",
    )

    database.scalar.side_effect = [
        pending_action,
        campaign,
    ]

    response = client.post(
        "/actions/1/approve",
        json={"comment": "Evidence verified."},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["action"]["status"] == "approved"
    assert data["action"]["reviewed_by"] == lead.id
    assert data["action"]["reviewed_at"] is not None
    assert data["action"]["is_simulated"] is True
    assert data["campaign_status"] == "contained"

    audits = [
        call.args[0]
        for call in database.add.call_args_list
        if isinstance(call.args[0], AuditLog)
    ]

    assert len(audits) == 2

    assert audits[0].event_type == "action_approved"
    assert audits[0].action_id == 1
    assert audits[0].user_id == lead.id

    assert audits[1].event_type == "campaign_status_changed"

    database.commit.assert_called_once()


def test_reject_action(
    client,
    lead,
    database,
    pending_action,
):
    """Rejection must preserve a complete audit record."""

    database.scalar.return_value = pending_action

    response = client.post(
        "/actions/1/reject",
        json={"comment": "Insufficient evidence."},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["action"]["status"] == "rejected"
    assert data["action"]["reviewed_by"] == lead.id
    assert data["action"]["reviewed_at"] is not None

    audit = database.add.call_args.args[0]

    assert isinstance(audit, AuditLog)
    assert audit.event_type == "action_rejected"
    assert audit.user_id == lead.id
    assert audit.action_id == 1

    database.commit.assert_called_once()


def test_duplicate_review(
    client,
    lead,
    database,
    pending_action,
):
    """Previously reviewed actions cannot be reviewed again."""

    pending_action.status = "approved"

    database.scalar.return_value = pending_action

    response = client.post(
        "/actions/1/approve",
        json={},
    )

    assert response.status_code == 409

    database.commit.assert_not_called()


def test_missing_action(
    client,
    lead,
    database,
):
    """Missing proposals return HTTP 404."""

    database.scalar.return_value = None

    response = client.post(
        "/actions/999999/approve",
        json={},
    )

    assert response.status_code == 404


def test_invalid_action_id(client, lead):
    """Reject invalid action identifiers."""

    response = client.post(
        "/actions/0/approve",
        json={},
    )

    assert response.status_code == 422


def test_invalid_status_filter(client, lead):
    """Reject unsupported status filters."""

    response = client.get("/actions?status=invalid")

    assert response.status_code == 422


def test_excessive_comment_length(client, lead):
    """Restrict review comment length."""

    response = client.post(
        "/actions/1/reject",
        json={"comment": "A" * 1001},
    )

    assert response.status_code == 422


def test_real_execution_prohibited(
    client,
    lead,
    database,
    pending_action,
):
    """Prevent non-simulated containment."""

    pending_action.is_simulated = False

    database.scalar.return_value = pending_action

    response = client.post(
        "/actions/1/approve",
        json={},
    )

    assert response.status_code == 409

    database.commit.assert_not_called()
