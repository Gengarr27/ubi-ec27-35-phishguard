"""Execute and audit PhishGuard Response Agent investigations."""

import argparse
import asyncio
import json
from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

import httpx
from langgraph.errors import GraphRecursionError
from sqlalchemy.exc import SQLAlchemyError

from ai.agent.planner import choose_tool
from ai.agent.recommendations import recommend
from ai.agent.tools import TOOLS
from ai.agent.workflow import investigate
from backend.app.database.session import get_session_factory
from backend.app.models import AuditLog
from backend.app.services.ollama_service import get_ai_settings


async def run_investigation(
    report_id: int,
    user_id: int | None = None,
) -> dict:
    """Investigate an email and persist the investigation trace."""

    if report_id < 1:
        raise ValueError("Report ID must be positive.")

    run_id = str(uuid4())

    started_at = datetime.now(UTC)

    start = perf_counter()

    trace = []
    evidence = {}
    proposals = []

    error = None

    status = "completed"

    try:
        evidence = await investigate(
            report_id=report_id,
            choose=choose_tool,
            tools=TOOLS,
            trace=trace,
            timeout=90,
        )

        proposals = recommend(evidence)

        if not proposals:
            status = "no_action_required"

    except TimeoutError:
        status = "failed"
        error = "Investigation timeout."

    except GraphRecursionError:
        status = "failed"
        error = "Maximum investigation steps exceeded."

    except (
        RuntimeError,
        ValueError,
        KeyError,
        TypeError,
        SQLAlchemyError,
        httpx.HTTPError,
    ) as exc:
        status = "failed"

        error = f"Investigation failed: {type(exc).__name__}"

    finished_at = datetime.now(UTC)

    duration = round(
        perf_counter() - start,
        3,
    )

    result = {
        "run_id": run_id,
        "report_id": report_id,
        "model": get_ai_settings().LLM_MODEL,
        "status": status,
        "started_at": started_at.isoformat(),
        "finished_at": finished_at.isoformat(),
        "duration_seconds": duration,
        "tool_call_count": len(trace),
        "trace": trace,
        "evidence": evidence,
        "recommendations": proposals,
        "requires_approval": bool(proposals),
        "is_simulated": True,
        "error": error,
    }

    factory = get_session_factory()

    with factory() as db, db.begin():
        audit = AuditLog(
            user_id=user_id,
            event_type="agent_investigation",
            entity_type="agent_run",
            entity_id=run_id,
            previous_state=None,
            new_state={
                "status": status,
                "report_id": report_id,
            },
            details=result,
            request_id=run_id,
        )

        db.add(audit)

    return result


def main() -> None:
    """Run an investigation from the command line."""

    parser = argparse.ArgumentParser(description="PhishGuard Response Agent")

    parser.add_argument(
        "--report-id",
        type=int,
        required=True,
    )

    args = parser.parse_args()

    result = asyncio.run(
        run_investigation(
            report_id=args.report_id,
        )
    )

    print("=" * 65)
    print("PHISHGUARD RESPONSE AGENT")
    print("=" * 65)

    print(f"Run ID: {result['run_id']}")
    print(f"Report ID: {result['report_id']}")
    print(f"Model: {result['model']}")
    print(f"Status: {result['status']}")

    print("-" * 65)
    print("TOOL EXECUTION TRACE")
    print("-" * 65)

    for index, entry in enumerate(
        result["trace"],
        start=1,
    ):
        print(f"{index}. {entry['tool']} | {entry['status']}")

    print("-" * 65)
    print("RECOMMENDATIONS")
    print("-" * 65)

    if result["recommendations"]:
        for action in result["recommendations"]:
            print(
                json.dumps(
                    {
                        "action": action["action_type"],
                        "target": action["target"],
                        "rationale": action["rationale"],
                        "citations": [
                            source["chunk_id"] for source in action["citations"]
                        ],
                    },
                    indent=4,
                )
            )

    elif result["status"] != "failed":
        print("No containment action recommended.")

    if result["error"]:
        print(f"Error: {result['error']}")

    print("-" * 65)

    print(f"Approval required: {result['requires_approval']}")

    print(f"Execution time: {result['duration_seconds']} seconds")

    print("Simulation only: True")
    print("=" * 65)

    if result["status"] == "failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
