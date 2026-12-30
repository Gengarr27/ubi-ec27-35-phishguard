"""Register all PhishGuard SQLAlchemy database models."""

from backend.app.models.action import Action
from backend.app.models.audit_log import AuditLog
from backend.app.models.campaign import Campaign
from backend.app.models.campaign_report import CampaignReport
from backend.app.models.data_quality_result import DataQualityResult
from backend.app.models.domain_age import DomainAge
from backend.app.models.indicator import Indicator
from backend.app.models.intel import Intel
from backend.app.models.knowledge_chunk import KnowledgeChunk
from backend.app.models.pipeline_run import PipelineRun
from backend.app.models.reported_email import ReportedEmail
from backend.app.models.user import User
from backend.app.models.verdict import Verdict

__all__ = [
    "Action",
    "AuditLog",
    "Campaign",
    "CampaignReport",
    "DataQualityResult",
    "DomainAge",
    "Indicator",
    "Intel",
    "KnowledgeChunk",
    "PipelineRun",
    "ReportedEmail",
    "User",
    "Verdict",
]
