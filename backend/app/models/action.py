"""SOC containment action database model."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class Action(Base):
    """Store proposed containment actions and approval decisions."""

    __tablename__ = "actions"

    __table_args__ = (
        CheckConstraint(
            "action_type IN ('block', 'purge', 'notify')",
            name="valid_action_type",
        ),
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="valid_action_status",
        ),
        CheckConstraint(
            "is_simulated = true",
            name="simulated_actions_only",
        ),
        CheckConstraint(
            """
            (
                status = 'pending'
                AND reviewed_by IS NULL
                AND reviewed_at IS NULL
            )
            OR
            (
                status IN ('approved', 'rejected')
                AND reviewed_by IS NOT NULL
                AND reviewed_at IS NOT NULL
            )
            """,
            name="valid_action_review",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    report_id: Mapped[int] = mapped_column(
        ForeignKey(
            "reported_emails.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    campaign_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "campaigns.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    proposed_by: Mapped[int] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    action_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        index=True,
    )

    target: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    rationale: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    evidence: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    citations: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pending",
        server_default="pending",
        index=True,
    )

    is_simulated: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    review_comment: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    proposed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
