"""Authenticated Response Agent API endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from backend.app.core.dependencies import get_current_user
from backend.app.database.session import get_db
from backend.app.models.user import User
from backend.app.schemas.agent import (
    AgentProposalResponse,
    AgentTraceResponse,
)
from backend.app.services import agent_service

router = APIRouter(
    tags=["Response Agent"],
)

Database = Annotated[
    Session,
    Depends(get_db),
]

CurrentUser = Annotated[
    User,
    Depends(get_current_user),
]

ReportID = Annotated[
    int,
    Path(ge=1, le=2147483647),
]


@router.post(
    "/actions/{report_id}/propose",
    response_model=AgentProposalResponse,
    summary="Investigate an email and propose containment",
)
def propose_actions(
    report_id: ReportID,
    db: Database,
    current_user: CurrentUser,
) -> AgentProposalResponse:
    """Create simulated actions awaiting SOC lead approval."""

    return agent_service.propose_actions(
        db=db,
        report_id=report_id,
        user_id=current_user.id,
    )


@router.get(
    "/agent/runs/{run_id}",
    response_model=AgentTraceResponse,
    summary="Retrieve an agent investigation trace",
)
def get_agent_trace(
    run_id: UUID,
    db: Database,
    current_user: CurrentUser,
) -> AgentTraceResponse:
    """Return the stored tool execution trace."""

    return agent_service.get_agent_trace(
        db=db,
        run_id=str(run_id),
        user_id=current_user.id,
        is_lead=current_user.role == "soc_lead",
    )
