"""Reported email database model."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class ReportedEmail(Base):
    """Store reported emails and parsed email metadata."""

    __tablename__ = "reported_emails"

    __table_args__ = (
        CheckConstraint(
            "url_count >= 0",
            name="non_negative_url_count",
        ),
        CheckConstraint(
            "attachment_count >= 0",
            name="non_negative_attachment_count",
        ),
        CheckConstraint(
            "status IN ('new', 'investigating', 'resolved', 'closed')",
            name="valid_report_status",
        ),
        Index(
            "ix_reported_emails_status_reported_at",
            "status",
            "reported_at",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    message_id: Mapped[str] = mapped_column(
        String(512),
        unique=True,
        nullable=False,
    )

    sender: Mapped[str] = mapped_column(
        String(320),
        nullable=False,
        index=True,
    )

    sender_domain: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    reply_to: Mapped[str | None] = mapped_column(
        String(320),
        nullable=True,
    )

    reply_to_domain: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    subject: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    body: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    reported_by: Mapped[str] = mapped_column(
        String(320),
        nullable=False,
        index=True,
    )

    reported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    received_hosts: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    urls: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    url_domains: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    attachment_hashes: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    url_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    attachment_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    has_url: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    has_attachment: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    domain_mismatch: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="new",
        server_default="new",
    )

    raw_email: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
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
