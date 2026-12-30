"""Business logic for Response Agent proposals."""

import asyncio

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ai.agent.run_agent import run_investigation
from backend.app.models import (
    Action,
    AuditLog,
    CampaignReport,
    KnowledgeChunk,
    ReportedEmail,
)
from backend.app.schemas.agent import (
    ActionResponse,
    AgentProposalResponse,
    AgentTraceResponse,
)

ALLOWED_ACTIONS = {
    "block",
    "purge",
    "notify",
}


def validate_citations(
    db: Session,
    citations: list[dict],
) -> None:
    """Verify citation references against stored policies."""

    if not citations:
        raise HTTPException(
            status_code=422,
            detail="A proposal requires supporting citations.",
        )

    source_ids = {citation["chunk_id"] for citation in citations}

    if not {"PB-07", "PB-08"}.issubset(source_ids):
        raise HTTPException(
            status_code=422,
            detail="Mandatory approval policies are missing.",
        )

    sources = db.scalars(
        select(KnowledgeChunk).where(KnowledgeChunk.chunk_id.in_(source_ids))
    ).all()

    stored = {source.chunk_id: source for source in sources}

    if set(stored) != source_ids:
        raise HTTPException(
            status_code=422,
            detail="Invalid playbook citation.",
        )

    for citation in citations:
        source = stored[citation["chunk_id"]]

        if (
            citation.get("document_name") != source.document_name
            or citation.get("excerpt") != source.content
        ):
            raise HTTPException(
                status_code=409,
                detail="Playbook evidence has changed. Retry investigation.",
            )


def propose_actions(
    db: Session,
    report_id: int,
    user_id: int,
) -> AgentProposalResponse:
    """Investigate a report and save pending simulated actions."""

    report = db.get(
        ReportedEmail,
        report_id,
    )

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Email report not found.",
        )

    if report.status in {"resolved", "closed"}:
        raise HTTPException(
            status_code=409,
            detail="This report is already resolved or closed.",
        )

    result = asyncio.run(
        run_investigation(
            report_id=report_id,
            user_id=user_id,
        )
    )

    if result["status"] == "failed":
        raise HTTPException(
            status_code=503,
            detail=(f"Agent investigation failed. Run ID: {result['run_id']}"),
        )

    locked_report = db.scalar(
        select(ReportedEmail)
        .where(ReportedEmail.id == report_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    if locked_report is None:
        raise HTTPException(
            status_code=404,
            detail="Email report no longer exists.",
        )

    if locked_report.status in {"resolved", "closed"}:
        raise HTTPException(
            status_code=409,
            detail="Report status changed during investigation.",
        )

    campaign_id = db.scalar(
        select(CampaignReport.campaign_id)
        .where(CampaignReport.report_id == report_id)
        .order_by(CampaignReport.campaign_id)
        .limit(1)
    )

    actions = []

    for proposal in result["recommendations"]:
        action_type = proposal["action_type"]

        if action_type not in ALLOWED_ACTIONS:
            raise HTTPException(
                status_code=422,
                detail="Unsupported containment action.",
            )

        validate_citations(
            db,
            proposal["citations"],
        )

        existing = db.scalar(
            select(Action).where(
                Action.report_id == report_id,
                Action.action_type == action_type,
                Action.target == proposal["target"],
                Action.status == "pending",
            )
        )

        if existing is not None:
            actions.append(ActionResponse.model_validate(existing))

            continue

        action = Action(
            report_id=report_id,
            campaign_id=campaign_id,
            proposed_by=user_id,
            action_type=action_type,
            target=proposal["target"],
            rationale=proposal["rationale"],
            evidence={
                "run_id": result["run_id"],
                "report": result["evidence"].get("get_report"),
                "intelligence": result["evidence"].get("lookup_indicator"),
                "campaigns": result["evidence"].get(
                    "find_campaign",
                    [],
                ),
            },
            citations=proposal["citations"],
            status="pending",
            is_simulated=True,
        )

        db.add(action)

        db.flush()

        audit = AuditLog(
            user_id=user_id,
            action_id=action.id,
            event_type="action_proposed",
            entity_type="action",
            entity_id=str(action.id),
            previous_state=None,
            new_state={
                "status": "pending",
                "action_type": action.action_type,
            },
            details={
                "run_id": result["run_id"],
                "report_id": report_id,
                "target": action.target,
                "is_simulated": True,
                "citations": action.citations,
            },
            request_id=result["run_id"],
        )

        db.add(audit)

        actions.append(ActionResponse.model_validate(action))

    response = AgentProposalResponse(
        run_id=result["run_id"],
        report_id=report_id,
        model=result["model"],
        status=result["status"],
        duration_seconds=result["duration_seconds"],
        tool_call_count=result["tool_call_count"],
        trace=result["trace"],
        recommendations=result["recommendations"],
        actions=actions,
        requires_approval=bool(actions),
        is_simulated=True,
    )

    db.commit()

    return response


def get_agent_trace(
    db: Session,
    run_id: str,
    user_id: int,
    is_lead: bool,
) -> AgentTraceResponse:
    """Retrieve an authorised agent investigation trace."""

    statement = select(AuditLog).where(
        AuditLog.event_type == "agent_investigation",
        AuditLog.entity_id == run_id,
    )

    if not is_lead:
        statement = statement.where(AuditLog.user_id == user_id)

    audit = db.scalar(statement)

    if audit is None:
        raise HTTPException(
            status_code=404,
            detail="Agent trace not found.",
        )

    return AgentTraceResponse.model_validate(audit.details)
