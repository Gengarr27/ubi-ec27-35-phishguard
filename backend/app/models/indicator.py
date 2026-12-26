"""Extracted and enriched email indicator database model."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class Indicator(Base):
    """Store extracted indicators and enrichment results."""

    __tablename__ = "indicators"

    __table_args__ = (
        CheckConstraint(
            "indicator_type IN ('domain', 'url', 'sha256')",
            name="valid_indicator_type",
        ),
        CheckConstraint(
            "reputation_score BETWEEN 0 AND 100",
            name="valid_indicator_reputation",
        ),
        CheckConstraint(
            "domain_age_days >= 0",
            name="valid_indicator_domain_age",
        ),
        CheckConstraint(
            "severity IN ('low', 'medium', 'high', 'critical')",
            name="valid_indicator_severity",
        ),
        Index(
            "ix_indicators_type_value",
            "indicator_type",
            "indicator_value",
        ),
        Index(
            "ix_indicators_report_blocklisted",
            "report_id",
            "is_blocklisted",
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
        nullable=False,
        index=True,
    )

    intel_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "intel.id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    domain_age_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "domain_ages.id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    indicator_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    indicator_value: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    source: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    is_blocklisted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    threat_category: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    severity: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    reputation_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    intel_source: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    domain_age_days: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    is_new_domain: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
