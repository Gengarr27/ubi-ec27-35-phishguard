"""Application audit log database model."""

from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class AuditLog(Base):
    """Store auditable application events."""

    __tablename__ = "audit_log"

    __table_args__ = (
        Index(
            "ix_audit_log_entity",
            "entity_type",
            "entity_id",
        ),
        Index(
            "ix_audit_log_user_created_at",
            "user_id",
            "created_at",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
    )

    action_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "actions.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    entity_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    entity_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    previous_state: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    new_state: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    details: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    request_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )
