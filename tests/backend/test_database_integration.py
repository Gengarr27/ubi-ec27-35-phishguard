"""PostgreSQL integration tests for PhishGuard."""

import os

import pytest
from sqlalchemy import func, inspect, select, text

from backend.app.database.base import Base
from backend.app.database.session import (
    check_database_connection,
    get_engine,
    get_session_factory,
)
from backend.app.models import (
    Campaign,
    CampaignReport,
    DataQualityResult,
    DomainAge,
    Indicator,
    Intel,
    PipelineRun,
    ReportedEmail,
    Verdict,
)

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1",
    reason="PostgreSQL integration tests are disabled",
)


@pytest.fixture
def db():
    """Provide a database session for integration tests."""

    factory = get_session_factory()

    with factory() as session:
        yield session


def test_database_connection():
    assert check_database_connection() is True


def test_pgvector_extension(db):
    version = db.execute(
        text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
    ).scalar_one()

    assert version


def test_vector_distance(db):
    distance = db.execute(
        text("SELECT '[1,2,3]'::vector <-> '[4,5,6]'::vector")
    ).scalar_one()

    assert distance == pytest.approx(5.196152422706632)


def test_database_tables():
    inspector = inspect(get_engine())

    actual_tables = set(inspector.get_table_names())
    expected_tables = set(Base.metadata.tables)

    assert expected_tables.issubset(actual_tables)
    assert "alembic_version" in actual_tables


def test_reported_email_count(db):
    count = db.scalar(select(func.count()).select_from(ReportedEmail))

    assert count == 3000


def test_unique_message_ids(db):
    count = db.scalar(select(func.count(func.distinct(ReportedEmail.message_id))))

    assert count == 3000


def test_indicator_count(db):
    count = db.scalar(select(func.count()).select_from(Indicator))

    assert count == 14641


def test_indicator_distribution(db):
    results = db.execute(
        select(
            Indicator.indicator_type,
            func.count(),
        ).group_by(Indicator.indicator_type)
    ).all()

    distribution = dict(results)

    assert distribution == {
        "domain": 11371,
        "url": 2371,
        "sha256": 899,
    }


def test_threat_intelligence_count(db):
    count = db.scalar(select(func.count()).select_from(Intel))

    assert count == 216


def test_domain_age_count(db):
    count = db.scalar(select(func.count()).select_from(DomainAge))

    assert count == 55


def test_verdict_distribution(db):
    results = db.execute(
        select(
            Verdict.verdict,
            func.count(),
        ).group_by(Verdict.verdict)
    ).all()

    distribution = dict(results)

    assert distribution == {
        "phishing": 850,
        "spam": 900,
        "benign": 1250,
    }


def test_risk_score_range(db):
    invalid_count = db.scalar(
        select(func.count())
        .select_from(Verdict)
        .where((Verdict.risk_score < 0) | (Verdict.risk_score > 100))
    )

    assert invalid_count == 0


def test_campaign_count(db):
    count = db.scalar(select(func.count()).select_from(Campaign))

    assert count == 24


def test_campaign_associations(db):
    count = db.scalar(select(func.count()).select_from(CampaignReport))

    assert count == 1200


def test_campaign_membership_integrity(db):
    results = db.execute(
        select(
            Campaign.id,
            Campaign.report_count,
            func.count(CampaignReport.report_id),
        )
        .outerjoin(
            CampaignReport,
            Campaign.id == CampaignReport.campaign_id,
        )
        .group_by(
            Campaign.id,
            Campaign.report_count,
        )
    ).all()

    assert len(results) == 24

    for _, expected, actual in results:
        assert expected == actual


def test_no_orphan_indicators(db):
    count = db.scalar(
        select(func.count())
        .select_from(Indicator)
        .outerjoin(
            ReportedEmail,
            Indicator.report_id == ReportedEmail.id,
        )
        .where(ReportedEmail.id.is_(None))
    )

    assert count == 0


def test_every_report_has_verdict(db):
    count = db.scalar(
        select(func.count())
        .select_from(ReportedEmail)
        .outerjoin(
            Verdict,
            ReportedEmail.id == Verdict.report_id,
        )
        .where(Verdict.id.is_(None))
    )

    assert count == 0


def test_pipeline_execution(db):
    latest_run = db.scalar(
        select(PipelineRun).order_by(PipelineRun.started_at.desc()).limit(1)
    )

    assert latest_run is not None
    assert latest_run.status == "PASS"
    assert latest_run.completed_stages == 9
    assert latest_run.target_layer == "gold"


def test_data_quality_results(db):
    latest_run = db.scalar(
        select(PipelineRun).order_by(PipelineRun.started_at.desc()).limit(1)
    )

    assert latest_run is not None

    checks = db.scalars(
        select(DataQualityResult).where(
            DataQualityResult.pipeline_run_id == latest_run.id
        )
    ).all()

    assert len(checks) == 8

    for check in checks:
        assert check.status == "PASS"
        assert check.failed == 0


def test_blocklisted_indicators(db):
    count = db.scalar(
        select(func.count())
        .select_from(Indicator)
        .where(Indicator.is_blocklisted.is_(True))
    )

    assert count == 3554


def test_blocklisted_report_count(db):
    count = db.scalar(
        select(func.count(func.distinct(Indicator.report_id))).where(
            Indicator.is_blocklisted.is_(True)
        )
    )

    assert count == 800
