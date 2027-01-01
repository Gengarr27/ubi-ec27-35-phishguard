"""SOC lead action approval API."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from backend.app.core.dependencies import require_soc_lead
from backend.app.database.session import get_db
from backend.app.models.user import User
from backend.app.schemas.approvals import (
    ActionStatus,
    ApprovalListResponse,
    ReviewRequest,
    ReviewResponse,
)
from backend.app.schemas.soc import APIError
from backend.app.services.approval_service import (
    list_actions,
    review_action,
)

router = APIRouter(
    prefix="/actions",
    tags=["Action Approvals"],
    responses={
        401: {
            "model": APIError,
            "description": "Authentication required",
        },
        403: {
            "model": APIError,
            "description": "SOC lead permission required",
        },
        404: {
            "model": APIError,
            "description": "Action not found",
        },
        409: {
            "model": APIError,
            "description": "Action cannot be reviewed",
        },
    },
)

Database = Annotated[Session, Depends(get_db)]

SOCLead = Annotated[User, Depends(require_soc_lead)]

ActionId = Annotated[
    int,
    Path(
        ge=1,
        le=2147483647,
    ),
]


@router.get(
    "",
    response_model=ApprovalListResponse,
    summary="List containment actions",
)
def get_actions(
    db: Database,
    current_user: SOCLead,
    status: ActionStatus | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ApprovalListResponse:
    """Retrieve containment proposals for SOC lead review."""

    return list_actions(
        db=db,
        status=status,
        page=page,
        page_size=page_size,
    )


@router.post(
    "/{id}/approve",
    response_model=ReviewResponse,
    summary="Approve a simulated containment action",
)
def approve_action(
    id: ActionId,
    payload: ReviewRequest,
    db: Database,
    current_user: SOCLead,
) -> ReviewResponse:
    """Approve a pending proposal and record the decision."""

    return review_action(
        db=db,
        action_id=id,
        reviewer=current_user,
        decision="approved",
        comment=payload.comment,
    )


@router.post(
    "/{id}/reject",
    response_model=ReviewResponse,
    summary="Reject a containment action",
)
def reject_action(
    id: ActionId,
    payload: ReviewRequest,
    db: Database,
    current_user: SOCLead,
) -> ReviewResponse:
    """Reject a pending proposal and record the decision."""

    return review_action(
        db=db,
        action_id=id,
        reviewer=current_user,
        decision="rejected",
        comment=payload.comment,
    )
