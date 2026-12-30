"""Bounded LangGraph investigation workflow."""

import asyncio
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

MAX_CALLS = 4

DEFAULT_TIMEOUT = 90


class State(TypedDict):
    """Investigation state shared between graph nodes."""

    report_id: int
    evidence: dict
    trace: list
    tool: str


def options(evidence: dict) -> list[str]:
    """Determine which investigation tools remain available."""

    if "get_report" not in evidence:
        return ["get_report"]

    tools = [
        "find_campaign",
        "search_playbook",
    ]

    if evidence["get_report"]["indicator"]:
        tools.append("lookup_indicator")

    return [name for name in tools if name not in evidence]


def arguments(state: State) -> dict:
    """Build validated arguments from investigation state."""

    tool = state["tool"]

    if tool == "get_report":
        return {
            "id": state["report_id"],
        }

    if tool == "find_campaign":
        return {
            "report_id": state["report_id"],
        }

    report = state["evidence"]["get_report"]

    if tool == "lookup_indicator":
        return {
            "value": report["indicator"]["value"],
        }

    return {
        "query": (
            f"Containment recommendations for "
            f"{report['verdict']} reports: "
            "block, purge, notify and SOC lead approval"
        ),
    }


async def investigate(
    report_id,
    choose,
    tools,
    trace,
    timeout=DEFAULT_TIMEOUT,
):
    """Run a bounded, read-only investigation."""

    async def plan(state):
        """Select the next permitted tool."""

        choices = options(state["evidence"])

        if not choices:
            return {"tool": ""}

        if len(state["trace"]) >= MAX_CALLS:
            raise RuntimeError("Tool limit reached")

        if len(choices) == 1:
            name = choices[0]

        else:
            name = await choose(
                choices,
                state["evidence"],
            )

        if name not in choices:
            raise ValueError("Invalid tool choice")

        return {
            "tool": name,
        }

    async def execute(state):
        """Execute a selected tool and record its result."""

        name = state["tool"]

        params = arguments(state)

        entry = {
            "tool": name,
            "input": params,
            "status": "started",
        }

        trace.append(entry)

        try:
            output = await asyncio.to_thread(
                tools[name],
                **params,
            )

        except (Exception, asyncio.CancelledError) as exc:
            entry.update(
                status="failed",
                error=type(exc).__name__,
            )

            raise

        entry.update(
            status="ok",
            output=output,
        )

        return {
            "evidence": {
                **state["evidence"],
                name: output,
            },
            "trace": list(trace),
        }

    graph = StateGraph(State)

    graph.add_node(
        "plan",
        plan,
    )

    graph.add_node(
        "execute",
        execute,
    )

    graph.add_edge(
        START,
        "plan",
    )

    graph.add_conditional_edges(
        "plan",
        lambda state: "execute" if state["tool"] else END,
    )

    graph.add_edge(
        "execute",
        "plan",
    )

    initial = {
        "report_id": report_id,
        "trace": [],
        "evidence": {},
        "tool": "",
    }

    async with asyncio.timeout(timeout):
        result = await graph.compile().ainvoke(
            initial,
            {
                "recursion_limit": 12,
            },
        )

    return result["evidence"]
