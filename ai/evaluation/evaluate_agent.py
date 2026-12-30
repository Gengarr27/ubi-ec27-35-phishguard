"""Evaluate response agent citation validity for AC-03."""

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean

from sqlalchemy import select

from ai.agent.run_agent import run_investigation
from backend.app.database.session import get_session_factory
from backend.app.models.indicator import Indicator
from backend.app.models.knowledge_chunk import KnowledgeChunk
from backend.app.models.verdict import Verdict

BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_FILE = BASE_DIR / "data" / "evaluation" / "agent_metrics.json"

SAMPLE_SIZE = 10


def select_reports() -> list[int]:
    """Select ten distinct phishing reports with blocklisted evidence."""

    factory = get_session_factory()

    with factory() as db:
        statement = (
            select(Verdict.report_id)
            .join(
                Indicator,
                Indicator.report_id == Verdict.report_id,
            )
            .where(
                Verdict.verdict == "phishing",
                Indicator.is_blocklisted.is_(True),
            )
            .distinct()
            .order_by(Verdict.report_id)
            .limit(SAMPLE_SIZE)
        )

        reports = list(db.scalars(statement).all())

    if len(reports) != SAMPLE_SIZE:
        raise ValueError("Insufficient phishing reports for evaluation.")

    return reports


def load_knowledge() -> dict:
    """Load authoritative knowledge base content."""

    factory = get_session_factory()

    with factory() as db:
        records = db.scalars(select(KnowledgeChunk)).all()

        knowledge = {
            record.chunk_id: {
                "document_name": record.document_name,
                "content": record.content,
            }
            for record in records
        }

    if not knowledge:
        raise ValueError("Knowledge base is empty.")

    return knowledge


def valid_citation(citation: dict, knowledge: dict) -> bool:
    """Verify a citation against the stored knowledge base."""

    chunk_id = citation.get("chunk_id")

    if chunk_id not in knowledge:
        return False

    source = knowledge[chunk_id]

    return (
        citation.get("document_name") == source["document_name"]
        and citation.get("excerpt") == source["content"]
        and bool(source["content"].strip())
    )


def evaluate_proposal(proposal: dict, knowledge: dict) -> bool:
    """Check mandatory containment and approval references."""

    citations = proposal.get("citations", [])

    if not citations:
        return False

    identifiers = {citation.get("chunk_id") for citation in citations}

    required = {"PB-07", "PB-08"}

    if proposal.get("action_type") == "notify":
        required.add("CT-06")

    return required.issubset(identifiers) and all(
        valid_citation(citation, knowledge) for citation in citations
    )


async def evaluate() -> dict:
    """Execute and evaluate ten real agent investigations."""

    reports = select_reports()
    knowledge = load_knowledge()

    results = []

    print("=" * 65)
    print("PHISHGUARD RESPONSE AGENT EVALUATION")
    print("=" * 65)
    print(f"Sample size: {len(reports)}")
    print(f"Knowledge chunks: {len(knowledge)}")
    print("-" * 65)

    for index, report_id in enumerate(reports, start=1):
        print(
            f"Running investigation {index}/{SAMPLE_SIZE} for report {report_id}...",
            flush=True,
        )

        result = await run_investigation(
            report_id=report_id,
        )

        proposals = result.get("recommendations", [])

        valid_count = sum(
            evaluate_proposal(proposal, knowledge) for proposal in proposals
        )

        citation_pass = (
            result["status"] == "completed"
            and bool(proposals)
            and valid_count == len(proposals)
        )

        trace = result.get("trace", [])

        trace_pass = (
            len(trace) == 4
            and all(entry["status"] == "ok" for entry in trace)
            and {entry["tool"] for entry in trace}
            == {
                "get_report",
                "lookup_indicator",
                "find_campaign",
                "search_playbook",
            }
        )

        approval_pass = (
            result.get("requires_approval") is True
            and result.get("is_simulated") is True
        )

        record = {
            "run_id": result["run_id"],
            "report_id": report_id,
            "model": result["model"],
            "status": result["status"],
            "duration_seconds": result["duration_seconds"],
            "tool_call_count": result["tool_call_count"],
            "proposal_count": len(proposals),
            "valid_proposals": valid_count,
            "action_types": [proposal["action_type"] for proposal in proposals],
            "citations": sorted(
                {
                    citation["chunk_id"]
                    for proposal in proposals
                    for citation in proposal["citations"]
                }
            ),
            "citation_pass": citation_pass,
            "trace_pass": trace_pass,
            "approval_pass": approval_pass,
            "error": result.get("error"),
        }

        results.append(record)

        outcome = "PASS" if citation_pass else "FAIL"

        print(
            f"Report {report_id} | "
            f"Actions: {len(proposals)} | "
            f"Citations: {outcome} | "
            f"Time: {result['duration_seconds']:.2f}s"
        )

    passed = sum(row["citation_pass"] for row in results)

    total_proposals = sum(row["proposal_count"] for row in results)

    valid_proposals = sum(row["valid_proposals"] for row in results)

    trace_count = sum(row["trace_pass"] for row in results)

    approval_count = sum(row["approval_pass"] for row in results)

    metrics = {
        "evaluated_at": datetime.now(UTC).isoformat(),
        "acceptance_criterion": "AC-03",
        "sample_size": SAMPLE_SIZE,
        "successful_runs": passed,
        "failed_runs": SAMPLE_SIZE - passed,
        "total_proposals": total_proposals,
        "valid_proposals": valid_proposals,
        "citation_success_pct": round(
            100 * passed / SAMPLE_SIZE,
            2,
        ),
        "proposal_citation_pct": (
            round(100 * valid_proposals / total_proposals, 2)
            if total_proposals
            else 0.0
        ),
        "complete_tool_traces": trace_count,
        "approval_required_runs": approval_count,
        "average_duration_seconds": round(
            mean(row["duration_seconds"] for row in results),
            3,
        ),
        "ac03_pass": passed == SAMPLE_SIZE,
        "overall_pass": (
            passed == SAMPLE_SIZE
            and trace_count == SAMPLE_SIZE
            and approval_count == SAMPLE_SIZE
        ),
        "results": results,
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_FILE.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8",
    )

    print("=" * 65)
    print("EVALUATION SUMMARY")
    print("=" * 65)
    print(f"Total runs: {SAMPLE_SIZE}")
    print(f"Successful runs: {passed}")
    print(f"Total proposals: {total_proposals}")
    print(f"Valid proposals: {valid_proposals}")
    print(f"Citation accuracy: {metrics['citation_success_pct']}%")
    print(f"Complete tool traces: {trace_count}/{SAMPLE_SIZE}")
    print(f"Approval required: {approval_count}/{SAMPLE_SIZE}")
    print(f"Average latency: {metrics['average_duration_seconds']}s")
    print(f"AC-03: {'PASS' if metrics['ac03_pass'] else 'FAIL'}")
    print(f"Results saved to: {OUTPUT_FILE}")
    print("=" * 65)

    return metrics


if __name__ == "__main__":
    evaluation = asyncio.run(evaluate())

    if not evaluation["overall_pass"]:
        raise SystemExit(1)
