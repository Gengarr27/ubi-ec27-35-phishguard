"""Unit tests for PhishGuard response agent tools."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from ai.agent import tools


@pytest.fixture
def database(monkeypatch):
    """Provide an isolated mock database session."""

    db = MagicMock()
    factory = MagicMock()

    factory.return_value.__enter__.return_value = db

    monkeypatch.setattr(
        tools,
        "get_session_factory",
        lambda: factory,
    )

    return db


def test_registered_tools():
    """Verify all required agent tools are registered."""

    assert set(tools.TOOLS) == {
        "get_report",
        "lookup_indicator",
        "find_campaign",
        "search_playbook",
    }


def test_tools_are_callable():
    """Verify every registered tool is callable."""

    for tool in tools.TOOLS.values():
        assert callable(tool)


def test_unknown_indicator(database):
    """Unknown indicators must not be marked as malicious."""

    database.scalars.return_value.all.return_value = []

    result = tools.lookup_indicator("unknown.example")

    assert result["matched"] is False
    assert result["is_blocklisted"] is False


def test_known_indicator(database):
    """Return intelligence for a known malicious domain."""

    database.scalars.return_value.all.return_value = [
        SimpleNamespace(
            indicator_type="domain",
            indicator_value="portal1.test",
            is_blocklisted=True,
            threat_category="phishing",
            severity="high",
            reputation_score=95,
            source="synthetic_intel",
        )
    ]

    result = tools.lookup_indicator("portal1.test")

    assert result["matched"] is True
    assert result["is_blocklisted"] is True
    assert result["value"] == "portal1.test"
    assert result["type"] == "domain"


def test_duplicate_intelligence(database):
    """Reject ambiguous intelligence records."""

    record = SimpleNamespace(
        indicator_value="portal1.test",
        indicator_type="domain",
    )

    database.scalars.return_value.all.return_value = [
        record,
        record,
    ]

    with pytest.raises(ValueError):
        tools.lookup_indicator("portal1.test")


def test_report_without_campaign(database):
    """Return an empty campaign list when none exists."""

    database.scalars.return_value.all.return_value = []

    result = tools.find_campaign(1)

    assert result == []


def test_no_execution_tools():
    """The response agent cannot execute containment actions."""

    prohibited = {
        "execute_action",
        "approve_action",
        "reject_action",
        "purge_email",
        "send_notification",
        "block_domain",
    }

    assert prohibited.isdisjoint(tools.TOOLS)


def test_indicator_lookup_is_read_only(database):
    """Intelligence lookup must not modify the database."""

    database.scalars.return_value.all.return_value = []

    tools.lookup_indicator("unknown.example")

    database.add.assert_not_called()
    database.delete.assert_not_called()
    database.commit.assert_not_called()
