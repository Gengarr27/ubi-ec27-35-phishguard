"""Authenticated SOC dashboard and investigation APIs."""

from typing import Annotated, Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)
from sqlalchemy.orm import Session

from backend.app.core.dependencies import get_current_user
from backend.app.database.session import get_db
from backend.app.models import ReportedEmail
from backend.app.schemas.soc import (
    APIError,
    CampaignDetail,
    CampaignListResponse,
    DashboardSummary,
    IndicatorResponse,
    PipelineRunResponse,
    QualityResultResponse,
    QueueResponse,
    ReportDetail,
    ReportStatus,
    SeverityType,
    VerdictType,
)
from backend.app.services import soc_service

router = APIRouter(
    dependencies=[Depends(get_current_user)],
    responses={
        401: {"model": APIError},
    },
)

Database = Annotated[Session, Depends(get_db)]

ReportID = Annotated[
    int,
    Path(ge=1, le=2147483647),
]


@router.get(
    "/dashboard/summary",
    tags=["Dashboard"],
    response_model=DashboardSummary,
    summary="Retrieve SOC dashboard statistics",
)
def dashboard_summary(db: Database):
    """Return dashboard metrics and distributions."""

    return soc_service.get_dashboard_summary(db)


@router.get(
    "/queue",
    tags=["SOC Triage"],
    response_model=QueueResponse,
    summary="Retrieve the filtered SOC triage queue",
    responses={
        400: {"model": APIError},
    },
)
def triage_queue(
    db: Database,
    page: Annotated[int, Query(ge=1, le=100000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    verdict: VerdictType | None = None,
    severity: SeverityType | None = None,
    status_filter: Annotated[
        ReportStatus | None,
        Query(alias="status"),
    ] = None,
    search: Annotated[
        str | None,
        Query(max_length=200),
    ] = None,
    min_risk: Annotated[
        int | None,
        Query(ge=0, le=100),
    ] = None,
    max_risk: Annotated[
        int | None,
        Query(ge=0, le=100),
    ] = None,
    has_attachment: bool | None = None,
    has_url: bool | None = None,
    sort_by: Literal[
        "risk_score",
        "reported_at",
        "sender",
        "subject",
    ] = "risk_score",
    sort_order: Literal["asc", "desc"] = "desc",
):
    """Search, filter, sort and paginate reported emails."""

    if min_risk is not None and max_risk is not None and min_risk > max_risk:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Minimum risk cannot exceed maximum risk.",
        )

    return soc_service.get_queue(
        db=db,
        page=page,
        page_size=page_size,
        verdict=verdict,
        severity=severity,
        status=status_filter,
        search=search,
        min_risk=min_risk,
        max_risk=max_risk,
        has_attachment=has_attachment,
        has_url=has_url,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get(
    "/reports/{report_id}",
    tags=["Email Investigation"],
    response_model=ReportDetail,
    summary="Retrieve a complete email investigation",
    responses={
        404: {"model": APIError},
    },
)
def report_detail(
    report_id: ReportID,
    db: Database,
):
    """Return email metadata, indicators and risk evidence."""

    result = soc_service.get_report_detail(
        db,
        report_id,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email report not found.",
        )

    return result


@router.get(
    "/reports/{report_id}/indicators",
    tags=["Email Investigation"],
    response_model=list[IndicatorResponse],
    summary="Retrieve enriched email indicators",
    responses={
        404: {"model": APIError},
    },
)
def report_indicators(
    report_id: ReportID,
    db: Database,
):
    """Return extracted indicators for a reported email."""

    report = db.get(ReportedEmail, report_id)

    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email report not found.",
        )

    return soc_service.get_report_indicators(
        db,
        report_id,
    )


@router.get(
    "/campaigns",
    tags=["Campaigns"],
    response_model=CampaignListResponse,
    summary="Retrieve detected phishing campaigns",
)
def campaigns(
    db: Database,
    page: Annotated[int, Query(ge=1, le=100000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    search: Annotated[
        str | None,
        Query(max_length=200),
    ] = None,
):
    """Return a searchable and paginated campaign list."""

    return soc_service.get_campaigns(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
    )


@router.get(
    "/campaigns/{campaign_id}",
    tags=["Campaigns"],
    response_model=CampaignDetail,
    summary="Retrieve campaign details and associated emails",
    responses={
        404: {"model": APIError},
    },
)
def campaign_detail(
    campaign_id: Annotated[
        str,
        Path(min_length=1, max_length=100),
    ],
    db: Database,
):
    """Return a campaign and its associated reported emails."""

    result = soc_service.get_campaign_detail(
        db,
        campaign_id,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found.",
        )

    return result


@router.get(
    "/quality/results",
    tags=["Data Engineering"],
    response_model=list[QualityResultResponse],
    summary="Retrieve the latest data quality results",
)
def quality_results(db: Database):
    """Return the latest persisted data quality checks."""

    return soc_service.get_quality_results(db)


@router.get(
    "/pipeline/runs",
    tags=["Data Engineering"],
    response_model=list[PipelineRunResponse],
    summary="Retrieve pipeline execution history",
)
def pipeline_runs(
    db: Database,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    """Return recent pipeline execution results."""

    return soc_service.get_pipeline_runs(
        db,
        limit,
    )
