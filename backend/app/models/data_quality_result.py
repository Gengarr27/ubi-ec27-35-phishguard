"""Data quality validation results database model."""

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class DataQualityResult(Base):
    """Store individual data quality check results."""

    __tablename__ = "data_quality_results"

    __table_args__ = (
        UniqueConstraint(
            "pipeline_run_id",
            "check_id",
            name="uq_quality_run_check",
        ),
        CheckConstraint(
            "status IN ('PASS', 'FAIL')",
            name="valid_quality_status",
        ),
        CheckConstraint(
            "checked >= 0",
            name="non_negative_checked_count",
        ),
        CheckConstraint(
            "failed >= 0 AND failed <= checked",
            name="valid_failed_count",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    pipeline_run_id: Mapped[int] = mapped_column(
        ForeignKey(
            "pipeline_runs.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    check_id: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    source: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    checked: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    failed: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    sample_rows: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
