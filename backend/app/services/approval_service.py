"""SOC lead approval and audit trail business logic."""

from datetime import UTC, datetime
from math import ceil
from typing import Literal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.models.action import Action
from backend.app.models.audit_log import AuditLog
from backend.app.models.campaign import Campaign
from backend.app.models.user import User
from backend.app.schemas.approvals import (
    ActionStatus,
    ApprovalListResponse,
    ApprovalResponse,
    ReviewResponse,
)


def list_actions(
    db: Session,
    status: ActionStatus | None,
    page: int,
    page_size: int,
) -> ApprovalListResponse:
    """Return paginated containment proposals."""

    statement = select(Action)
    count_statement = select(func.count(Action.id))

    if status is not None:
        statement = statement.where(Action.status == status)

        count_statement = count_statement.where(
            Action.status == status,
        )

    total = db.scalar(count_statement) or 0

    statement = (
        statement.order_by(
            Action.proposed_at.desc(),
            Action.id.desc(),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    actions = db.scalars(statement).all()

    return ApprovalListResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=ceil(total / page_size),
        items=[ApprovalResponse.model_validate(action) for action in actions],
    )


def update_campaign(
    db: Session,
    action: Action,
    reviewer: User,
    request_id: str,
) -> str | None:
    """Update campaign progress after simulated approval."""

    if action.campaign_id is None:
        return None

    campaign = db.scalar(
        select(Campaign).where(Campaign.id == action.campaign_id).with_for_update()
    )

    if campaign is None:
        raise HTTPException(
            status_code=409,
            detail="Associated campaign was not found.",
        )

    previous_status = campaign.status

    if campaign.status in {"contained", "closed"}:
        return campaign.status

    if action.action_type in {"block", "purge"}:
        campaign.status = "contained"

    elif action.action_type == "notify":
        campaign.status = "investigating"

    if previous_status != campaign.status:
        db.add(
            AuditLog(
                user_id=reviewer.id,
                action_id=action.id,
                event_type="campaign_status_changed",
                entity_type="campaign",
                entity_id=str(campaign.id),
                previous_state={
                    "status": previous_status,
                },
                new_state={
                    "status": campaign.status,
                },
                details={
                    "campaign_id": campaign.campaign_id,
                    "action_id": action.id,
                    "is_simulated": True,
                },
                request_id=request_id,
            )
        )

    return campaign.status


def review_action(
    db: Session,
    action_id: int,
    reviewer: User,
    decision: Literal["approved", "rejected"],
    comment: str | None,
) -> ReviewResponse:
    """Review a pending action and persist its audit event."""

    if reviewer.role != "soc_lead":
        raise HTTPException(
            status_code=403,
            detail="SOC lead permission required.",
        )

    if decision not in {"approved", "rejected"}:
        raise HTTPException(
            status_code=422,
            detail="Invalid review decision.",
        )

    action = db.scalar(
        select(Action)
        .where(Action.id == action_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    if action is None:
        raise HTTPException(
            status_code=404,
            detail="Containment action not found.",
        )

    if action.status != "pending":
        raise HTTPException(
            status_code=409,
            detail="This action has already been reviewed.",
        )

    if action.is_simulated is not True:
        raise HTTPException(
            status_code=409,
            detail="Only simulated containment actions are supported.",
        )

    request_id = str(uuid4())

    reviewed_at = datetime.now(UTC)

    previous_status = action.status

    action.status = decision
    action.reviewed_by = reviewer.id
    action.reviewed_at = reviewed_at
    action.review_comment = comment or None

    db.add(
        AuditLog(
            user_id=reviewer.id,
            action_id=action.id,
            event_type=f"action_{decision}",
            entity_type="action",
            entity_id=str(action.id),
            previous_state={
                "status": previous_status,
            },
            new_state={
                "status": decision,
                "reviewed_by": reviewer.id,
                "reviewed_at": reviewed_at.isoformat(),
            },
            details={
                "report_id": action.report_id,
                "campaign_id": action.campaign_id,
                "action_type": action.action_type,
                "target": action.target,
                "comment": action.review_comment,
                "is_simulated": True,
            },
            request_id=request_id,
        )
    )

    campaign_status = None

    if decision == "approved":
        campaign_status = update_campaign(
            db=db,
            action=action,
            reviewer=reviewer,
            request_id=request_id,
        )

    db.flush()

    response = ReviewResponse(
        message=f"Containment action {decision} successfully.",
        action=ApprovalResponse.model_validate(action),
        campaign_status=campaign_status,
    )

    db.commit()

    return response
