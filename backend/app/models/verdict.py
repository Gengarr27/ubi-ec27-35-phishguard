"""Email verdict and risk scoring database model."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class Verdict(Base):
    """Store explainable email risk scores and verdicts."""

    __tablename__ = "verdicts"

    __table_args__ = (
        CheckConstraint(
            "risk_score BETWEEN 0 AND 100",
            name="valid_risk_score",
        ),
        CheckConstraint(
            "verdict IN ('phishing', 'spam', 'benign')",
            name="valid_email_verdict",
        ),
        CheckConstraint(
            "severity IN ('low', 'medium', 'high', 'critical')",
            name="valid_verdict_severity",
        ),
        CheckConstraint(
            "youngest_domain_days >= 0",
            name="valid_youngest_domain_age",
        ),
        Index(
            "ix_verdicts_verdict_severity",
            "verdict",
            "severity",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    report_id: Mapped[int] = mapped_column(
        ForeignKey(
            "reported_emails.id",
            ondelete="CASCADE",
        ),
        unique=True,
        nullable=False,
    )

    risk_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
    )

    verdict: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    blocklisted_types: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    youngest_domain_days: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    promotional_subject: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    points: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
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
