"""Phishing campaign database model."""

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class Campaign(Base):
    """Store detected phishing campaign clusters."""

    __tablename__ = "campaigns"

    __table_args__ = (
        CheckConstraint(
            "report_count >= 1",
            name="positive_campaign_report_count",
        ),
        CheckConstraint(
            "last_seen >= first_seen",
            name="valid_campaign_time_range",
        ),
        CheckConstraint(
            "status IN ('open', 'investigating', 'contained', 'closed')",
            name="valid_campaign_status",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    campaign_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    sender_domain: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    subject_pattern: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    first_seen: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    last_seen: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    report_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="open",
        server_default="open",
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
