"""Synthetic domain registration and age database model."""

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class DomainAge(Base):
    """Store synthetic domain registration information."""

    __tablename__ = "domain_ages"

    __table_args__ = (
        CheckConstraint(
            "domain_age_days >= 0",
            name="non_negative_domain_age",
        ),
        CheckConstraint(
            "registration_date <= reference_date",
            name="valid_registration_date",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    domain: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    registration_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    reference_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    domain_age_days: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    is_new_domain: Mapped[bool] = mapped_column(
        Boolean,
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
