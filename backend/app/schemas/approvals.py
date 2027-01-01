"""SOC lead action approval schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ActionStatus = Literal["pending", "approved", "rejected"]


class ReviewRequest(BaseModel):
    """Optional SOC lead review comment."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    comment: str | None = Field(
        default=None,
        max_length=1000,
    )


class ApprovalResponse(BaseModel):
    """Containment action and review information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int
    campaign_id: int | None

    proposed_by: int
    reviewed_by: int | None

    action_type: str
    target: str
    rationale: str

    evidence: dict
    citations: list[dict]

    status: ActionStatus
    is_simulated: bool

    review_comment: str | None

    proposed_at: datetime
    reviewed_at: datetime | None


class ApprovalListResponse(BaseModel):
    """Paginated containment actions."""

    total: int
    page: int
    page_size: int
    total_pages: int

    items: list[ApprovalResponse]


class ReviewResponse(BaseModel):
    """Result of a containment review."""

    message: str
    action: ApprovalResponse
    campaign_status: str | None
