"""SOC dashboard and investigation business logic."""

from math import ceil

from sqlalchemy import distinct, func, or_, select
from sqlalchemy.orm import Session

from backend.app.models import (
    Action,
    Campaign,
    CampaignReport,
    DataQualityResult,
    Indicator,
    PipelineRun,
    ReportedEmail,
    Verdict,
)
from backend.app.schemas.soc import (
    CampaignDetail,
    CampaignListResponse,
    CampaignSummary,
    DashboardSummary,
    QueueItem,
    QueueResponse,
    ReportDetail,
)


def get_dashboard_summary(
    db: Session,
) -> DashboardSummary:
    """Calculate SOC dashboard statistics."""

    total_reports = db.scalar(select(func.count()).select_from(ReportedEmail))

    verdict_distribution = dict(
        db.execute(
            select(
                Verdict.verdict,
                func.count(),
            ).group_by(Verdict.verdict)
        ).all()
    )

    severity_distribution = dict(
        db.execute(
            select(
                Verdict.severity,
                func.count(),
            ).group_by(Verdict.severity)
        ).all()
    )

    status_distribution = dict(
        db.execute(
            select(
                ReportedEmail.status,
                func.count(),
            ).group_by(ReportedEmail.status)
        ).all()
    )

    total_campaigns = db.scalar(select(func.count()).select_from(Campaign))

    total_indicators = db.scalar(select(func.count()).select_from(Indicator))

    blocklisted_indicators = db.scalar(
        select(func.count())
        .select_from(Indicator)
        .where(Indicator.is_blocklisted.is_(True))
    )

    affected_reports = db.scalar(
        select(func.count(distinct(Indicator.report_id))).where(
            Indicator.is_blocklisted.is_(True)
        )
    )

    pending_actions = db.scalar(
        select(func.count()).select_from(Action).where(Action.status == "pending")
    )

    return DashboardSummary(
        total_reports=total_reports,
        phishing_reports=verdict_distribution.get("phishing", 0),
        spam_reports=verdict_distribution.get("spam", 0),
        benign_reports=verdict_distribution.get("benign", 0),
        total_campaigns=total_campaigns,
        total_indicators=total_indicators,
        blocklisted_indicators=blocklisted_indicators,
        affected_reports=affected_reports,
        pending_actions=pending_actions,
        severity_distribution=severity_distribution,
        status_distribution=status_distribution,
        verdict_distribution=verdict_distribution,
    )


def build_queue_query():
    """Build the shared email and verdict query."""

    return select(
        ReportedEmail.id,
        ReportedEmail.message_id,
        ReportedEmail.sender,
        ReportedEmail.sender_domain,
        ReportedEmail.subject,
        ReportedEmail.reported_by,
        ReportedEmail.reported_at,
        ReportedEmail.status,
        ReportedEmail.url_count,
        ReportedEmail.attachment_count,
        Verdict.risk_score,
        Verdict.verdict,
        Verdict.severity,
    ).join(
        Verdict,
        Verdict.report_id == ReportedEmail.id,
    )


def get_queue(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    verdict: str | None = None,
    severity: str | None = None,
    status: str | None = None,
    search: str | None = None,
    min_risk: int | None = None,
    max_risk: int | None = None,
    has_attachment: bool | None = None,
    has_url: bool | None = None,
    sort_by: str = "risk_score",
    sort_order: str = "desc",
) -> QueueResponse:
    """Retrieve filtered and paginated triage records."""

    query = build_queue_query()

    if verdict:
        query = query.where(Verdict.verdict == verdict)

    if severity:
        query = query.where(Verdict.severity == severity)

    if status:
        query = query.where(ReportedEmail.status == status)

    if min_risk is not None:
        query = query.where(Verdict.risk_score >= min_risk)

    if max_risk is not None:
        query = query.where(Verdict.risk_score <= max_risk)

    if has_attachment is not None:
        query = query.where(ReportedEmail.has_attachment.is_(has_attachment))

    if has_url is not None:
        query = query.where(ReportedEmail.has_url.is_(has_url))

    if search and search.strip():
        term = search.strip()

        query = query.where(
            or_(
                ReportedEmail.subject.icontains(
                    term,
                    autoescape=True,
                ),
                ReportedEmail.sender.icontains(
                    term,
                    autoescape=True,
                ),
                ReportedEmail.message_id.icontains(
                    term,
                    autoescape=True,
                ),
                ReportedEmail.reported_by.icontains(
                    term,
                    autoescape=True,
                ),
            )
        )

    total = db.scalar(select(func.count()).select_from(query.subquery()))

    sort_columns = {
        "risk_score": Verdict.risk_score,
        "reported_at": ReportedEmail.reported_at,
        "sender": ReportedEmail.sender,
        "subject": ReportedEmail.subject,
    }

    sort_column = sort_columns[sort_by]

    ordering = sort_column.asc() if sort_order == "asc" else sort_column.desc()

    query = (
        query.order_by(
            ordering,
            ReportedEmail.id.asc(),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    rows = db.execute(query).mappings().all()

    items = [QueueItem.model_validate(row) for row in rows]

    return QueueResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=ceil(total / page_size),
        items=items,
    )


def get_report_indicators(
    db: Session,
    report_id: int,
) -> list[Indicator]:
    """Retrieve all indicators for a report."""

    return list(
        db.scalars(
            select(Indicator)
            .where(Indicator.report_id == report_id)
            .order_by(Indicator.id)
        )
    )


def get_report_detail(
    db: Session,
    report_id: int,
) -> ReportDetail | None:
    """Retrieve complete email investigation information."""

    report = db.get(
        ReportedEmail,
        report_id,
    )

    if report is None:
        return None

    verdict = db.scalar(select(Verdict).where(Verdict.report_id == report_id))

    indicators = get_report_indicators(
        db,
        report_id,
    )

    campaign_ids = db.scalars(
        select(Campaign.campaign_id)
        .join(
            CampaignReport,
            CampaignReport.campaign_id == Campaign.id,
        )
        .where(CampaignReport.report_id == report_id)
        .order_by(Campaign.campaign_id)
    ).all()

    return ReportDetail(
        id=report.id,
        message_id=report.message_id,
        sender=report.sender,
        sender_domain=report.sender_domain,
        reply_to=report.reply_to,
        reply_to_domain=report.reply_to_domain,
        subject=report.subject,
        body=report.body,
        reported_by=report.reported_by,
        reported_at=report.reported_at,
        received_hosts=report.received_hosts,
        urls=report.urls,
        url_domains=report.url_domains,
        attachment_hashes=report.attachment_hashes,
        url_count=report.url_count,
        attachment_count=report.attachment_count,
        has_url=report.has_url,
        has_attachment=report.has_attachment,
        domain_mismatch=report.domain_mismatch,
        status=report.status,
        verdict=verdict,
        indicators=indicators,
        campaign_ids=list(campaign_ids),
    )


def get_campaigns(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    search: str | None = None,
) -> CampaignListResponse:
    """Retrieve detected phishing campaigns."""

    query = select(Campaign)

    if search and search.strip():
        term = search.strip()

        query = query.where(
            or_(
                Campaign.campaign_id.icontains(
                    term,
                    autoescape=True,
                ),
                Campaign.sender_domain.icontains(
                    term,
                    autoescape=True,
                ),
                Campaign.subject_pattern.icontains(
                    term,
                    autoescape=True,
                ),
            )
        )

    total = db.scalar(select(func.count()).select_from(query.subquery()))

    query = (
        query.order_by(
            Campaign.last_seen.desc(),
            Campaign.id.asc(),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    campaigns = db.scalars(query).all()

    return CampaignListResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=ceil(total / page_size),
        items=[CampaignSummary.model_validate(campaign) for campaign in campaigns],
    )


def get_campaign_detail(
    db: Session,
    campaign_id: str,
) -> CampaignDetail | None:
    """Retrieve a campaign and its associated reports."""

    campaign = db.scalar(select(Campaign).where(Campaign.campaign_id == campaign_id))

    if campaign is None:
        return None

    query = (
        build_queue_query()
        .join(
            CampaignReport,
            CampaignReport.report_id == ReportedEmail.id,
        )
        .where(CampaignReport.campaign_id == campaign.id)
        .order_by(
            Verdict.risk_score.desc(),
            ReportedEmail.id.asc(),
        )
    )

    rows = db.execute(query).mappings().all()

    reports = [QueueItem.model_validate(row) for row in rows]

    return CampaignDetail(
        **CampaignSummary.model_validate(campaign).model_dump(),
        reports=reports,
    )


def get_quality_results(
    db: Session,
) -> list[DataQualityResult]:
    """Retrieve quality results from the latest pipeline run."""

    latest_run = db.scalar(
        select(PipelineRun)
        .order_by(
            PipelineRun.started_at.desc(),
            PipelineRun.id.desc(),
        )
        .limit(1)
    )

    if latest_run is None:
        return []

    return list(
        db.scalars(
            select(DataQualityResult)
            .where(DataQualityResult.pipeline_run_id == latest_run.id)
            .order_by(DataQualityResult.check_id)
        )
    )


def get_pipeline_runs(
    db: Session,
    limit: int = 20,
) -> list[PipelineRun]:
    """Retrieve recent pipeline execution history."""

    return list(
        db.scalars(
            select(PipelineRun)
            .order_by(
                PipelineRun.started_at.desc(),
                PipelineRun.id.desc(),
            )
            .limit(limit)
        )
    )
