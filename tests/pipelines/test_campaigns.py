from datetime import UTC, datetime, timedelta

import pytest

from pipelines.gold.campaigns import cluster
from pipelines.gold.evaluate_campaigns import evaluate


def reports(count=5, domain="sender.test", start=0):
    """Generate synthetic reports for clustering tests."""

    base = datetime(
        2026,
        12,
        1,
        tzinfo=UTC,
    )

    return [
        {
            "message_id": f"M{i}",
            "sender_domain": domain,
            "reported_by": f"user{i}@office.example",
            "subject": f"Account Review #{i}",
            "reported_at": (base + timedelta(minutes=i)).isoformat(),
        }
        for i in range(start, start + count)
    ]


def test_minimum_size():

    assert cluster(reports(4)) == []

    assert cluster(reports())[0]["report_count"] == 5


def test_subject_normalisation():

    rows = reports()

    rows[0]["subject"] = "ACCOUNT REVIEW #999"

    assert cluster(rows)[0]["subject_pattern"] == "account review"


def test_internal_excluded():

    assert cluster(reports(domain="office.example")) == []


def test_different_domains():

    rows = reports() + reports(
        domain="other.test",
        start=5,
    )

    assert len(cluster(rows)) == 2


def test_different_subjects():

    rows = reports()

    rows[-1]["subject"] = "Another topic"

    assert cluster(rows) == []


def test_window_boundary():

    rows = reports()

    # Exactly 12 hours
    rows[-1]["reported_at"] = "2026-12-01T12:00:00+00:00"

    assert len(cluster(rows)) == 1

    # One second beyond 12 hours
    rows[-1]["reported_at"] = "2026-12-01T12:00:01+00:00"

    assert cluster(rows) == []


def test_order_independence():

    rows = reports(10)

    assert cluster(rows) == cluster(rows[::-1])


def test_exact_match():

    rows = reports()

    truth = {r["message_id"]: {"campaign_id": "A"} for r in rows}

    result = evaluate(
        cluster(rows),
        truth,
    )

    assert result["precision_pct"] == 100

    assert result["recovery_pct"] == 100


def test_extra_member_invalidates_match():

    truth = {f"M{i}": {"campaign_id": "A"} for i in range(5)}

    truth["M5"] = {"campaign_id": None}

    result = evaluate(
        cluster(reports(6)),
        truth,
    )

    assert result["exact_matches"] == 0

    assert result["missed_campaigns"] == ["A"]


@pytest.mark.parametrize(
    "count,expected",
    [
        (3, False),
        (4, True),
    ],
)
def test_recovery_threshold(count, expected):

    truth = {f"M{i}": {"campaign_id": f"C{i // 5}"} for i in range(25)}

    groups = [
        {"message_ids": [f"M{5 * i + j}" for j in range(5)]} for i in range(count)
    ]

    assert evaluate(groups, truth)["meets_80_pct"] is expected


def test_overlapping_clusters():

    truth = {"M1": {"campaign_id": "A"}}

    with pytest.raises(ValueError):
        evaluate(
            [{"message_ids": ["M1"]}] * 2,
            truth,
        )
