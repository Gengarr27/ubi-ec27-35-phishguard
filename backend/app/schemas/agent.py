"""PhishGuard Response Agent API schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class AgentToolTrace(BaseModel):
    """Individual agent tool execution."""

    tool: str
    input: dict
    status: str
    output: dict | list | None = None
    error: str | None = None


class ActionResponse(BaseModel):
    """Persisted simulated containment action."""

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    report_id: int
    campaign_id: int | None

    proposed_by: int
    reviewed_by: int | None

    action_type: Literal[
        "block",
        "purge",
        "notify",
    ]

    target: str
    rationale: str

    evidence: dict
    citations: list[dict]

    status: Literal[
        "pending",
        "approved",
        "rejected",
    ]

    is_simulated: bool

    review_comment: str | None

    proposed_at: datetime
    reviewed_at: datetime | None


class AgentProposalResponse(BaseModel):
    """Agent investigation and proposal result."""

    run_id: str
    report_id: int
    model: str
    status: str

    duration_seconds: float

    tool_call_count: int
    trace: list[AgentToolTrace]

    recommendations: list[dict]

    actions: list[ActionResponse]

    requires_approval: bool

    is_simulated: bool


class AgentTraceResponse(BaseModel):
    """Previously recorded investigation trace."""

    run_id: str
    report_id: int
    model: str
    status: str

    started_at: datetime
    finished_at: datetime

    duration_seconds: float

    tool_call_count: int
    trace: list[AgentToolTrace]

    evidence: dict
    recommendations: list[dict]

    requires_approval: bool
    is_simulated: bool

    error: str | None
