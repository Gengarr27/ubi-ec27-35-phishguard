"""Integration tests for SOC business APIs."""

import os
from time import perf_counter
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from backend.app.core.dependencies import get_current_user
from backend.app.main import app
from backend.app.models import User

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1",
    reason="Requires PostgreSQL reference dataset.",
)


@pytest.fixture
def client():
    """Provide an authenticated SOC test client."""

    def override_user():
        return User(
            id=1,
            username="test_analyst",
            email="analyst@office.example",
            full_name="Test Analyst",
            password_hash="unused",
            role="analyst",
            is_active=True,
        )

    app.dependency_overrides[get_current_user] = override_user

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(
            get_current_user,
            None,
        )


def test_dashboard_summary(client):
    response = client.get("/dashboard/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["total_reports"] == 3000
    assert data["phishing_reports"] == 850
    assert data["spam_reports"] == 900
    assert data["benign_reports"] == 1250
    assert data["total_campaigns"] == 24
    assert data["total_indicators"] == 14641


def test_queue(client):
    response = client.get("/queue")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3000
    assert data["page"] == 1
    assert data["page_size"] == 20
    assert data["total_pages"] == 150
    assert len(data["items"]) == 20


def test_queue_pagination(client):
    first = client.get(
        "/queue",
        params={"page": 1, "page_size": 10},
    ).json()

    second = client.get(
        "/queue",
        params={"page": 2, "page_size": 10},
    ).json()

    first_ids = {row["id"] for row in first["items"]}

    second_ids = {row["id"] for row in second["items"]}

    assert len(first_ids) == 10
    assert len(second_ids) == 10
    assert first_ids.isdisjoint(second_ids)


@pytest.mark.parametrize(
    ("verdict", "expected"),
    [
        ("phishing", 850),
        ("spam", 900),
        ("benign", 1250),
    ],
)
def test_verdict_filter(
    client,
    verdict,
    expected,
):
    response = client.get(
        "/queue",
        params={"verdict": verdict},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == expected

    assert all(item["verdict"] == verdict for item in data["items"])


def test_multiple_filters(client):
    response = client.get(
        "/queue",
        params={
            "verdict": "phishing",
            "severity": "critical",
            "page_size": 10,
        },
    )

    assert response.status_code == 200
    assert response.json()["total"] == 738


def test_risk_filter(client):
    response = client.get(
        "/queue",
        params={"min_risk": 80},
    )

    assert response.status_code == 200

    assert all(row["risk_score"] >= 80 for row in response.json()["items"])


def test_invalid_risk_range(client):
    response = client.get(
        "/queue",
        params={
            "min_risk": 90,
            "max_risk": 20,
        },
    )

    assert response.status_code == 400


def test_invalid_page_size(client):
    response = client.get(
        "/queue",
        params={"page_size": 500},
    )

    assert response.status_code == 422


def test_queue_search(client):
    response = client.get(
        "/queue",
        params={"search": "report-0001"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_empty_search(client):
    response = client.get(
        "/queue",
        params={"search": "nonexistent-report-xyz999"},
    )

    assert response.status_code == 200
    assert response.json()["items"] == []


def test_queue_sorting(client):
    response = client.get(
        "/queue",
        params={
            "sort_by": "risk_score",
            "sort_order": "desc",
        },
    )

    scores = [item["risk_score"] for item in response.json()["items"]]

    assert scores == sorted(scores, reverse=True)


def test_report_detail(client):
    report_id = client.get("/queue").json()["items"][0]["id"]

    response = client.get(f"/reports/{report_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == report_id
    assert "body" in data
    assert "verdict" in data
    assert "indicators" in data
    assert "campaign_ids" in data


def test_missing_report(client):
    response = client.get("/reports/999999999")

    assert response.status_code == 404


def test_report_indicators(client):
    report_id = client.get("/queue").json()["items"][0]["id"]

    response = client.get(f"/reports/{report_id}/indicators")

    assert response.status_code == 200
    assert len(response.json()) > 0


def test_campaigns(client):
    response = client.get("/campaigns")

    assert response.status_code == 200
    assert response.json()["total"] == 24


def test_campaign_detail(client):
    campaigns = client.get("/campaigns").json()

    campaign_id = campaigns["items"][0]["campaign_id"]

    response = client.get(f"/campaigns/{campaign_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["report_count"] == 50
    assert len(data["reports"]) == 50


def test_missing_campaign(client):
    response = client.get("/campaigns/UNKNOWN-CAMPAIGN")

    assert response.status_code == 404


def test_quality_results(client):
    response = client.get("/quality/results")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 8

    assert all(item["status"] == "PASS" for item in data)


def test_pipeline_runs(client):
    response = client.get("/pipeline/runs")

    assert response.status_code == 200

    data = response.json()

    assert len(data) >= 1
    assert data[0]["status"] == "PASS"


def test_request_id(client):
    response = client.get("/queue")

    request_id = response.headers["X-Request-ID"]

    assert UUID(request_id)


def test_unique_request_ids(client):
    first = client.get("/queue")
    second = client.get("/queue")

    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_standard_error_response(client):
    response = client.get("/reports/999999999")

    data = response.json()

    assert data["status_code"] == 404
    assert "detail" in data
    assert "request_id" in data

    assert data["request_id"] == response.headers["X-Request-ID"]


def test_queue_performance(client):
    """AC-05: verify queue response under two seconds."""

    timings = []

    for attempt in range(1, 6):
        start = perf_counter()

        response = client.get(
            "/queue",
            params={
                "page": 1,
                "page_size": 20,
            },
        )

        elapsed = perf_counter() - start

        assert response.status_code == 200

        timings.append(elapsed)

        print(f"\nRequest {attempt}: {elapsed:.4f} seconds")

        print(f"API processing time: {response.headers['X-Response-Time-Ms']} ms")

    average = sum(timings) / len(timings)

    print("\nQueue performance summary")
    print("-" * 40)
    print(f"First request: {timings[0]:.4f} seconds")
    print(f"Fastest: {min(timings):.4f} seconds")
    print(f"Slowest: {max(timings):.4f} seconds")
    print(f"Average: {average:.4f} seconds")

    assert max(timings) < 2.0, (
        "Queue response exceeded the two-second acceptance threshold."
    )


def test_unauthenticated_queue():
    with TestClient(app) as client:
        response = client.get("/queue")

    assert response.status_code == 401
