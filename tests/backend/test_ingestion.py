"""Transactional synthetic email ingestion tests."""

import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.core.dependencies import get_current_user
from backend.app.database.session import get_db, get_engine
from backend.app.main import app
from backend.app.models import (
    AuditLog,
    Indicator,
    ReportedEmail,
    User,
    Verdict,
)

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1",
    reason="Requires PostgreSQL integration database.",
)


@pytest.fixture
def db():
    """Provide an isolated transaction for each ingestion test."""

    connection = get_engine().connect()

    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        expire_on_commit=False,
    )

    try:
        yield session

    finally:
        session.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()


@pytest.fixture
def client(db):
    """Provide a temporary authenticated analyst."""

    identifier = uuid4().hex[:12]

    user = User(
        username=f"test_{identifier}",
        email=f"{identifier}@office.example",
        full_name="Test Analyst",
        password_hash="unused",
        role="analyst",
        is_active=True,
    )

    db.add(user)
    db.flush()

    def override_db():
        yield db

    def override_user():
        return user

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_user

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(
            get_current_user,
            None,
        )


@pytest.fixture
def payload():
    """Create a unique synthetic report."""

    return {
        "message_id": f"<manual-{uuid4().hex}@mail.example>",
        "from": "updates@office.example",
        "reply_to": "desk@office.example",
        "to": "employee@office.example",
        "subject": "Project meeting update",
        "body": "The project meeting is scheduled tomorrow.",
        "urls": [],
        "attachments": [],
        "received_headers": ["from office.example by mail.example"],
        "reported_by": "employee@office.example",
        "reported_at": "2026-12-28T09:00:00+00:00",
    }


def test_successful_ingestion(client, payload):
    response = client.post(
        "/reports/ingest",
        json=payload,
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["message_id"] == payload["message_id"]
    assert data["status"] == "new"
    assert data["indicator_count"] > 0
    assert 0 <= data["risk_score"] <= 100


def test_ingestion_persistence(client, payload, db):
    response = client.post(
        "/reports/ingest",
        json=payload,
    )

    assert response.status_code == 201

    report_id = response.json()["report_id"]

    report = db.get(ReportedEmail, report_id)

    assert report is not None
    assert report.message_id == payload["message_id"]

    verdict = db.scalar(select(Verdict).where(Verdict.report_id == report_id))

    assert verdict is not None

    count = db.scalar(
        select(func.count())
        .select_from(Indicator)
        .where(Indicator.report_id == report_id)
    )

    assert count > 0


def test_ingestion_audit_log(client, payload, db):
    response = client.post(
        "/reports/ingest",
        json=payload,
    )

    assert response.status_code == 201

    report_id = response.json()["report_id"]

    audit = db.scalar(
        select(AuditLog).where(
            AuditLog.entity_id == str(report_id),
            AuditLog.event_type == "REPORT_INGESTED",
        )
    )

    assert audit is not None
    assert audit.user_id is not None

    assert audit.request_id == response.headers["X-Request-ID"]


def test_duplicate_ingestion(client, payload):
    first = client.post(
        "/reports/ingest",
        json=payload,
    )

    second = client.post(
        "/reports/ingest",
        json=payload,
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_missing_subject(client, payload):
    del payload["subject"]

    response = client.post(
        "/reports/ingest",
        json=payload,
    )

    assert response.status_code == 422


def test_invalid_timestamp(client, payload):
    payload["reported_at"] = "2026-12-28T09:00:00"

    response = client.post(
        "/reports/ingest",
        json=payload,
    )

    assert response.status_code == 422


def test_invalid_attachment_hash(client, payload):
    payload["attachments"] = [
        {
            "filename": "sample.pdf",
            "sha256": "invalid",
        }
    ]

    response = client.post(
        "/reports/ingest",
        json=payload,
    )

    assert response.status_code == 422


def test_invalid_sender(client, payload):
    payload["from"] = "invalid-address"

    response = client.post(
        "/reports/ingest",
        json=payload,
    )

    assert response.status_code == 422


def test_reject_unknown_fields(client, payload):
    payload["ground_truth"] = "phishing"

    response = client.post(
        "/reports/ingest",
        json=payload,
    )

    assert response.status_code == 422


def test_ingestion_requires_authentication(payload):
    with TestClient(app) as client:
        response = client.post(
            "/reports/ingest",
            json=payload,
        )

    assert response.status_code == 401


def test_failed_ingestion_rolls_back(
    client,
    payload,
    db,
    monkeypatch,
):
    """Ensure a failed database write leaves no email record."""

    original_flush = db.flush

    failure_triggered = False

    def failing_flush(*args, **kwargs):
        nonlocal failure_triggered

        inserting_report = any(isinstance(obj, ReportedEmail) for obj in db.new)

        original_flush(*args, **kwargs)

        if inserting_report:
            failure_triggered = True
            raise ValueError("Simulated persistence failure.")

    with monkeypatch.context() as patch:
        patch.setattr(
            db,
            "flush",
            failing_flush,
        )

        response = client.post(
            "/reports/ingest",
            json=payload,
        )

    assert failure_triggered
    assert response.status_code == 422

    report = db.scalar(
        select(ReportedEmail).where(ReportedEmail.message_id == payload["message_id"])
    )

    assert report is None
