"""Campaign and reported email association model."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class CampaignReport(Base):
    """Associate reported emails with detected campaigns."""

    __tablename__ = "campaign_reports"

    campaign_id: Mapped[int] = mapped_column(
        ForeignKey(
            "campaigns.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )

    report_id: Mapped[int] = mapped_column(
        ForeignKey(
            "reported_emails.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
