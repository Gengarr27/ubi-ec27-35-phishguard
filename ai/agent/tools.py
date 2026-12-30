"""Read-only investigation tools for the PhishGuard agent."""

from sqlalchemy import select

from ai.rag.retriever import retrieve
from backend.app.database.session import get_session_factory
from backend.app.models import (
    Campaign,
    CampaignReport,
    Indicator,
    Intel,
    KnowledgeChunk,
    ReportedEmail,
    Verdict,
)


def get_report(**kwargs) -> dict:
    """Retrieve a reported email and its risk classification."""

    report_id = kwargs["id"]

    factory = get_session_factory()

    with factory() as db:
        report = db.get(
            ReportedEmail,
            report_id,
        )

        if report is None:
            raise ValueError("Email report not found.")

        verdict = db.scalar(select(Verdict).where(Verdict.report_id == report_id))

        if verdict is None:
            raise ValueError("Email verdict not available.")

        indicators = db.scalars(
            select(Indicator)
            .where(Indicator.report_id == report_id)
            .order_by(
                Indicator.is_blocklisted.desc(),
                Indicator.id.asc(),
            )
        ).all()

        priority = {
            "sha256": 0,
            "url": 1,
            "domain": 2,
        }

        indicators = sorted(
            indicators,
            key=lambda row: (
                not row.is_blocklisted,
                priority.get(row.indicator_type, 3),
                row.id,
            ),
        )

        selected = None

        if indicators:
            item = indicators[0]

            selected = {
                "type": item.indicator_type,
                "value": item.indicator_value,
                "is_blocklisted": item.is_blocklisted,
                "source": item.source,
            }

        return {
            "report_id": report.id,
            "message_id": report.message_id,
            "sender_domain": report.sender_domain,
            "reported_by": report.reported_by,
            "status": report.status,
            "verdict": verdict.verdict,
            "severity": verdict.severity,
            "risk_score": verdict.risk_score,
            "risk_points": verdict.points,
            "has_attachment": report.has_attachment,
            "has_url": report.has_url,
            "indicator_count": len(indicators),
            "blocklisted_count": sum(row.is_blocklisted for row in indicators),
            "indicator": selected,
        }


def lookup_indicator(value: str) -> dict:
    """Look up an indicator in the synthetic intelligence feed."""

    if not value.strip():
        raise ValueError("Indicator cannot be empty.")

    factory = get_session_factory()

    with factory() as db:
        records = db.scalars(select(Intel).where(Intel.indicator_value == value)).all()

        if not records:
            return {
                "value": value,
                "matched": False,
                "is_blocklisted": False,
            }

        if len(records) != 1:
            raise ValueError("Ambiguous indicator match.")

        record = records[0]

        return {
            "value": record.indicator_value,
            "type": record.indicator_type,
            "matched": True,
            "is_blocklisted": record.is_blocklisted,
            "threat_category": record.threat_category,
            "severity": record.severity,
            "reputation_score": record.reputation_score,
            "source": record.source,
        }


def find_campaign(report_id: int) -> list[dict]:
    """Find campaigns associated with a reported email."""

    factory = get_session_factory()

    with factory() as db:
        campaigns = db.scalars(
            select(Campaign)
            .join(
                CampaignReport,
                CampaignReport.campaign_id == Campaign.id,
            )
            .where(CampaignReport.report_id == report_id)
            .order_by(Campaign.id)
        ).all()

        return [
            {
                "id": campaign.id,
                "campaign_id": campaign.campaign_id,
                "sender_domain": campaign.sender_domain,
                "report_count": campaign.report_count,
                "status": campaign.status,
                "first_seen": campaign.first_seen.isoformat(),
                "last_seen": campaign.last_seen.isoformat(),
            }
            for campaign in campaigns
        ]


def search_playbook(query: str) -> list[dict]:
    """Retrieve relevant security policies and approval rules."""

    if not query.strip():
        raise ValueError("Playbook query cannot be empty.")

    factory = get_session_factory()

    with factory() as db:
        results = retrieve(
            db,
            query,
            top_k=3,
        )

        sources = {
            item.chunk_id: {
                "chunk_id": item.chunk_id,
                "document_name": item.document_name,
                "section_title": item.section_title,
                "excerpt": item.content,
                "similarity": item.similarity,
                "retrieval_method": "semantic",
            }
            for item in results
        }

        required_ids = [
            "PB-07",
            "PB-08",
            "CT-06",
        ]

        required = db.scalars(
            select(KnowledgeChunk).where(KnowledgeChunk.chunk_id.in_(required_ids))
        ).all()

        for item in required:
            if item.chunk_id not in sources:
                sources[item.chunk_id] = {
                    "chunk_id": item.chunk_id,
                    "document_name": item.document_name,
                    "section_title": item.section_title,
                    "excerpt": item.content,
                    "similarity": None,
                    "retrieval_method": "mandatory_policy",
                }

        return list(sources.values())


TOOLS = {
    "get_report": get_report,
    "lookup_indicator": lookup_indicator,
    "find_campaign": find_campaign,
    "search_playbook": search_playbook,
}
