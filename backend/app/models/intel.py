"""Synthetic threat intelligence database model."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class Intel(Base):
    """Store synthetic threat intelligence indicators."""

    __tablename__ = "intel"

    __table_args__ = (
        UniqueConstraint(
            "indicator_type",
            "indicator_value",
            name="uq_intel_type_value",
        ),
        CheckConstraint(
            "indicator_type IN ('domain', 'url', 'sha256')",
            name="valid_intel_type",
        ),
        CheckConstraint(
            "severity IN ('low', 'medium', 'high', 'critical')",
            name="valid_intel_severity",
        ),
        CheckConstraint(
            "reputation_score BETWEEN 0 AND 100",
            name="valid_reputation_score",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    indicator_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    indicator_value: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    is_blocklisted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    threat_category: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    reputation_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    source: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
