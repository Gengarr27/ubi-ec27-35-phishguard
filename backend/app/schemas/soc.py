"""SOC dashboard and investigation response schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

VerdictType = Literal["phishing", "spam", "benign"]

SeverityType = Literal["critical", "high", "medium", "low"]

ReportStatus = Literal[
    "new",
    "investigating",
    "resolved",
    "closed",
]


class APIError(BaseModel):
    """Standard API error response."""

    detail: str
    status_code: int
    request_id: str


class DashboardSummary(BaseModel):
    """SOC dashboard statistics."""

    total_reports: int
    phishing_reports: int
    spam_reports: int
    benign_reports: int
    total_campaigns: int
    total_indicators: int
    blocklisted_indicators: int
    affected_reports: int
    pending_actions: int
    severity_distribution: dict[str, int]
    status_distribution: dict[str, int]
    verdict_distribution: dict[str, int]


class QueueItem(BaseModel):
    """Individual SOC triage queue record."""

    id: int
    message_id: str
    sender: str
    sender_domain: str
    subject: str
    reported_by: str
    reported_at: datetime
    status: str
    risk_score: int
    verdict: str
    severity: str
    url_count: int
    attachment_count: int


class QueueResponse(BaseModel):
    """Paginated SOC triage queue."""

    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[QueueItem]


class IndicatorResponse(BaseModel):
    """Extracted and enriched threat indicator."""

    id: int
    indicator_type: str
    indicator_value: str
    source: str
    is_blocklisted: bool
    threat_category: str | None
    severity: str | None
    reputation_score: int | None
    intel_source: str | None
    domain_age_days: int | None
    is_new_domain: bool | None

    model_config = ConfigDict(from_attributes=True)


class VerdictResponse(BaseModel):
    """Explainable email verdict."""

    risk_score: int
    verdict: str
    severity: str
    blocklisted_types: list[str]
    youngest_domain_days: int | None
    promotional_subject: bool
    points: dict[str, int]

    model_config = ConfigDict(from_attributes=True)


class ReportDetail(BaseModel):
    """Complete email investigation response."""

    id: int
    message_id: str
    sender: str
    sender_domain: str
    reply_to: str | None
    reply_to_domain: str | None
    subject: str
    body: str
    reported_by: str
    reported_at: datetime
    received_hosts: list[str]
    urls: list[str]
    url_domains: list[str]
    attachment_hashes: list[str]
    url_count: int
    attachment_count: int
    has_url: bool
    has_attachment: bool
    domain_mismatch: bool
    status: str
    verdict: VerdictResponse | None
    indicators: list[IndicatorResponse]
    campaign_ids: list[str]


class CampaignSummary(BaseModel):
    """Campaign summary information."""

    id: int
    campaign_id: str
    sender_domain: str
    subject_pattern: str
    first_seen: datetime
    last_seen: datetime
    report_count: int
    status: str

    model_config = ConfigDict(from_attributes=True)


class CampaignListResponse(BaseModel):
    """Paginated campaign response."""

    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[CampaignSummary]


class CampaignDetail(CampaignSummary):
    """Campaign details and associated reports."""

    reports: list[QueueItem]


class QualityResultResponse(BaseModel):
    """Individual data quality validation result."""

    check_id: str
    name: str
    source: str
    checked: int
    failed: int
    status: str
    checked_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PipelineRunResponse(BaseModel):
    """Pipeline execution information."""

    id: int
    seed: int
    target_layer: str
    status: str
    started_at: datetime
    finished_at: datetime | None
    duration_seconds: float | None
    completed_stages: int
    failed_stage: str | None
    stages: list[dict]

    model_config = ConfigDict(from_attributes=True)
