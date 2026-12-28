"""Synthetic email ingestion schemas."""

from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class AttachmentInput(BaseModel):
    """Synthetic attachment metadata."""

    model_config = ConfigDict(extra="forbid")

    filename: str = Field(
        min_length=1,
        max_length=255,
    )

    sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")


class EmailIngestionRequest(BaseModel):
    """Request schema for synthetic reported emails."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "message_id": "<manual-0001@mail.example>",
                "from": "updates@office.example",
                "reply_to": "desk@office.example",
                "to": "employee@office.example",
                "subject": "Project meeting update",
                "body": "The project meeting is scheduled tomorrow.",
                "urls": [],
                "attachments": [],
                "received_headers": ["from office.example by mail.example"],
                "reported_by": "employee@office.example",
                "reported_at": "2026-12-28T09:00:00+00:00",
            }
        },
    )

    message_id: str = Field(
        min_length=1,
        max_length=512,
    )

    sender: str = Field(
        alias="from",
        min_length=3,
        max_length=320,
    )

    reply_to: str = Field(
        min_length=3,
        max_length=320,
    )

    to: str = Field(
        min_length=3,
        max_length=320,
    )

    subject: str = Field(
        min_length=1,
        max_length=500,
    )

    body: str = Field(
        min_length=1,
        max_length=50000,
    )

    urls: list[str] = Field(
        default_factory=list,
        max_length=100,
    )

    attachments: list[AttachmentInput] = Field(
        default_factory=list,
        max_length=30,
    )

    received_headers: list[str] = Field(
        min_length=1,
        max_length=30,
    )

    reported_by: str = Field(
        min_length=3,
        max_length=320,
    )

    reported_at: datetime

    @field_validator("reported_at")
    @classmethod
    def validate_timestamp(
        cls,
        value: datetime,
    ) -> datetime:
        """Require a timezone-aware timestamp."""

        if value.tzinfo is None:
            raise ValueError("Timezone information is required.")

        return value

    @field_validator(
        "sender",
        "reply_to",
        "to",
        "reported_by",
    )
    @classmethod
    def validate_email_address(
        cls,
        value: str,
    ) -> str:
        """Validate email address structure."""

        value = value.strip()

        if value.count("@") != 1 or any(char.isspace() for char in value):
            raise ValueError("Invalid email address.")

        local, domain = value.rsplit("@", 1)

        if not local or not domain or len(domain) > 253:
            raise ValueError("Invalid email address.")

        return value

    @field_validator("urls", "received_headers")
    @classmethod
    def validate_string_lengths(
        cls,
        values: list[str],
    ) -> list[str]:
        """Reject empty or oversized indicator strings."""

        if any(not value.strip() or len(value) > 2048 for value in values):
            raise ValueError("Invalid indicator length.")

        return values


class EmailIngestionResponse(BaseModel):
    """Successful email ingestion response."""

    report_id: int
    message_id: str
    verdict: str
    risk_score: int
    severity: str
    indicator_count: int
    status: str
    message: str
