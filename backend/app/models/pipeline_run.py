"""Data pipeline execution history database model."""

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    Integer,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class PipelineRun(Base):
    """Store pipeline execution results and stage timings."""

    __tablename__ = "pipeline_runs"

    __table_args__ = (
        CheckConstraint(
            "status IN ('RUNNING', 'PASS', 'FAIL')",
            name="valid_pipeline_status",
        ),
        CheckConstraint(
            "target_layer IN ('bronze', 'silver', 'gold')",
            name="valid_pipeline_target",
        ),
        CheckConstraint(
            "duration_seconds >= 0",
            name="non_negative_pipeline_duration",
        ),
        CheckConstraint(
            "completed_stages >= 0",
            name="non_negative_completed_stages",
        ),
        CheckConstraint(
            "finished_at >= started_at",
            name="valid_pipeline_time_range",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    seed: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    target_layer: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    duration_seconds: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    completed_stages: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    failed_stage: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    stages: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
