"""Tests for the LangGraph investigation workflow."""

import asyncio

import pytest

from ai.agent.workflow import (
    MAX_CALLS,
    investigate,
    options,
)


async def choose_last(choices, evidence):
    """Select the last available investigation tool."""

    return choices[-1]


async def choose_first(choices, evidence):
    """Select the first available investigation tool."""

    return choices[0]


def build_tools(indicator=True):
    """Construct isolated investigation tools."""

    def get_report(**kwargs):
        return {
            "report_id": kwargs["id"],
            "verdict": "phishing",
            "severity": "critical",
            "risk_score": 100,
            "indicator": ({"value": "portal1.test"} if indicator else None),
        }

    def lookup_indicator(value):
        return {
            "value": value,
            "is_blocklisted": True,
        }

    def find_campaign(report_id):
        return {
            "report_id": report_id,
            "campaign_id": "CMP-001",
        }

    def search_playbook(query):
        return [
            {
                "chunk_id": "PB-07",
                "query": query,
            }
        ]

    return {
        "get_report": get_report,
        "lookup_indicator": lookup_indicator,
        "find_campaign": find_campaign,
        "search_playbook": search_playbook,
    }


def test_initial_tool():
    assert options({}) == ["get_report"]


def test_complete_investigation():
    trace = []

    result = asyncio.run(
        investigate(
            2,
            choose_last,
            build_tools(),
            trace,
        )
    )

    assert len(trace) == 4

    assert result["get_report"]["risk_score"] == 100

    assert result["lookup_indicator"]["is_blocklisted"]

    assert result["find_campaign"]["campaign_id"] == "CMP-001"

    assert result["search_playbook"][0]["chunk_id"] == "PB-07"


def test_model_driven_tool_order():
    first_trace = []
    second_trace = []

    asyncio.run(
        investigate(
            2,
            choose_first,
            build_tools(),
            first_trace,
        )
    )

    asyncio.run(
        investigate(
            2,
            choose_last,
            build_tools(),
            second_trace,
        )
    )

    assert first_trace[1]["tool"] != second_trace[1]["tool"]


def test_indicator_argument():
    trace = []

    asyncio.run(
        investigate(
            2,
            choose_last,
            build_tools(),
            trace,
        )
    )

    indicator_call = next(
        entry for entry in trace if entry["tool"] == "lookup_indicator"
    )

    assert indicator_call["input"] == {"value": "portal1.test"}


def test_missing_indicator():
    trace = []

    result = asyncio.run(
        investigate(
            2,
            choose_last,
            build_tools(indicator=False),
            trace,
        )
    )

    assert "lookup_indicator" not in result

    assert len(trace) == 3


def test_no_duplicate_calls():
    trace = []

    asyncio.run(
        investigate(
            2,
            choose_last,
            build_tools(),
            trace,
        )
    )

    names = [entry["tool"] for entry in trace]

    assert len(names) == len(set(names))


def test_tool_limit():
    trace = []

    asyncio.run(
        investigate(
            2,
            choose_first,
            build_tools(),
            trace,
        )
    )

    assert len(trace) <= MAX_CALLS


def test_trace_structure():
    trace = []

    asyncio.run(
        investigate(
            2,
            choose_last,
            build_tools(),
            trace,
        )
    )

    for entry in trace:
        assert entry["status"] == "ok"
        assert "input" in entry
        assert "output" in entry
        assert "tool" in entry


def test_invalid_tool_rejected():
    async def invalid_choice(choices, evidence):
        return "approve_action"

    trace = []

    with pytest.raises(
        ValueError,
        match="Invalid tool choice",
    ):
        asyncio.run(
            investigate(
                2,
                invalid_choice,
                build_tools(),
                trace,
            )
        )


def test_failed_tool_recorded():
    def failed_lookup(value):
        raise RuntimeError("Simulated lookup failure")

    tools = build_tools()

    tools["lookup_indicator"] = failed_lookup

    trace = []

    with pytest.raises(
        RuntimeError,
        match="Simulated lookup failure",
    ):
        asyncio.run(
            investigate(
                2,
                choose_last,
                tools,
                trace,
            )
        )

    assert trace[-1]["status"] == "failed"
    assert trace[-1]["error"] == "RuntimeError"


def test_workflow_timeout():
    async def slow_planner(choices, evidence):
        await asyncio.sleep(2)

        return choices[0]

    with pytest.raises(TimeoutError):
        asyncio.run(
            investigate(
                2,
                slow_planner,
                build_tools(),
                [],
                timeout=0.1,
            )
        )


def test_no_execution_tools():
    trace = []

    result = asyncio.run(
        investigate(
            2,
            choose_last,
            build_tools(),
            trace,
        )
    )

    forbidden = {
        "execute_action",
        "approve_action",
        "reject_action",
        "purge_mailbox",
        "block_domain",
    }

    assert not forbidden.intersection(result)
