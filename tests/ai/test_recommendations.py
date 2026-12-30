"""Tests for evidence-based containment recommendations."""

import pytest

from ai.agent.recommendations import recommend


@pytest.fixture
def evidence():
    """Create verified synthetic investigation evidence."""

    indicator = {
        "type": "domain",
        "value": "portal1.test",
        "is_blocklisted": True,
    }

    return {
        "get_report": {
            "verdict": "phishing",
            "indicator": indicator,
            "message_id": "<report-0002@mail.example>",
            "reported_by": "user@office.example",
        },
        "lookup_indicator": indicator.copy(),
        "find_campaign": [
            {
                "report_count": 50,
                "status": "open",
            }
        ],
        "search_playbook": [
            {"chunk_id": chunk_id}
            for chunk_id in [
                "PB-07",
                "PB-08",
                "CT-06",
            ]
        ],
    }


def test_block_recommendation(evidence):
    rows = recommend(evidence)

    assert rows[0]["action_type"] == "block"
    assert rows[0]["target"] == "portal1.test"


def test_notification(evidence):
    rows = recommend(evidence)

    assert rows[1]["action_type"] == "notify"

    assert rows[1]["target"] == "user@office.example"


def test_attachment_purge(evidence):
    for row in [
        evidence["get_report"]["indicator"],
        evidence["lookup_indicator"],
    ]:
        row.update(
            type="sha256",
            value="a" * 64,
        )

    action = recommend(evidence)[0]

    assert action["action_type"] == "purge"

    assert action["target"] == "<report-0002@mail.example>"


def test_url_block(evidence):
    for row in [
        evidence["get_report"]["indicator"],
        evidence["lookup_indicator"],
    ]:
        row.update(
            type="url",
            value="https://portal1.test/review",
        )

    action = recommend(evidence)[0]

    assert action["action_type"] == "block"

    assert action["target"] == "https://portal1.test/review"


@pytest.mark.parametrize(
    "verdict",
    ["benign", "spam"],
)
def test_non_phishing(evidence, verdict):
    evidence["get_report"]["verdict"] = verdict

    assert recommend(evidence) == []


def test_missing_indicator(evidence):
    evidence["get_report"]["indicator"] = None

    assert recommend(evidence) == []


def test_unconfirmed_indicator(evidence):
    evidence["lookup_indicator"]["is_blocklisted"] = False

    assert recommend(evidence) == []


def test_indicator_mismatch(evidence):
    evidence["lookup_indicator"]["value"] = "other.test"

    assert recommend(evidence) == []


def test_missing_policy(evidence):
    evidence["search_playbook"] = []

    with pytest.raises(ValueError):
        recommend(evidence)


def test_no_campaign_notification(evidence):
    evidence["find_campaign"] = []

    rows = recommend(evidence)

    assert len(rows) == 1
    assert rows[0]["action_type"] == "block"


def test_closed_campaign(evidence):
    evidence["find_campaign"][0]["status"] = "closed"

    assert len(recommend(evidence)) == 1


def test_all_recommendations_have_citations(evidence):
    for action in recommend(evidence):
        source_ids = {source["chunk_id"] for source in action["citations"]}

        assert "PB-07" in source_ids
        assert "PB-08" in source_ids


def test_no_approval_or_execution(evidence):
    for action in recommend(evidence):
        assert "approved" not in action
        assert "executed" not in action
        assert "reviewed_by" not in action
