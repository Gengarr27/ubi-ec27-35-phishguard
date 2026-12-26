"""Load validated PhishGuard datasets into PostgreSQL."""

from collections import defaultdict, deque
from datetime import date, datetime
from typing import Any

from sqlalchemy import insert, select
from sqlalchemy.orm import Session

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


def parse_datetime(value: str) -> datetime:
    """Convert ISO timestamps into timezone-aware datetime objects."""

    parsed = datetime.fromisoformat(value)

    if parsed.tzinfo is None:
        raise ValueError(f"Timezone information missing: {value}")

    return parsed


def bulk_insert(
    session: Session,
    model: Any,
    records: list[dict],
    batch_size: int = 1000,
) -> None:
    """Insert database records in manageable batches."""

    for start in range(0, len(records), batch_size):
        batch = records[start : start + batch_size]

        session.execute(
            insert(model),
            batch,
            execution_options={"render_nulls": True},
        )

    session.flush()


def load_emails(
    session: Session,
    datasets: dict,
) -> dict[str, int]:
    """Load reported emails and return message ID mappings."""

    bronze_lookup = {
        record["message_id"]: record for record in datasets["bronze_emails"]
    }

    existing = {
        email.message_id: email for email in session.scalars(select(ReportedEmail))
    }

    records = []

    for email in datasets["parsed_emails"]:
        message_id = email["message_id"]

        raw_email = bronze_lookup[message_id]

        values = {
            **email,
            "reported_at": parse_datetime(email["reported_at"]),
            "body": raw_email["body"],
            "raw_email": raw_email,
        }

        if message_id in existing:
            current = existing[message_id]

            if current.raw_email != raw_email:
                raise ValueError(f"Conflicting email identity: {message_id}")

            for field, value in values.items():
                setattr(current, field, value)

            continue

        records.append(values)

    bulk_insert(
        session,
        ReportedEmail,
        records,
    )

    result = session.execute(
        select(
            ReportedEmail.message_id,
            ReportedEmail.id,
        )
    )

    return {
        message_id: report_id
        for message_id, report_id in result
        if message_id in bronze_lookup
    }


def load_domain_ages(
    session: Session,
    datasets: dict,
) -> dict[str, int]:
    """Load synthetic domain registration records."""

    existing = {row.domain: row for row in session.scalars(select(DomainAge))}

    records = []

    for item in datasets["domain_ages"]:
        domain = item["domain"]

        values = {
            **item,
            "registration_date": date.fromisoformat(item["registration_date"]),
            "reference_date": date.fromisoformat(item["reference_date"]),
        }

        if domain in existing:
            current = existing[domain]

            for field, value in values.items():
                setattr(current, field, value)

        else:
            records.append(values)

    bulk_insert(
        session,
        DomainAge,
        records,
    )

    result = session.execute(
        select(
            DomainAge.domain,
            DomainAge.id,
        )
    )

    return {domain: domain_id for domain, domain_id in result}


def load_intel(
    session: Session,
    datasets: dict,
) -> dict[tuple[str, str], int]:
    """Load synthetic threat intelligence records."""

    existing = {
        (row.indicator_type, row.indicator_value): row
        for row in session.scalars(select(Intel))
    }

    records = []

    for item in datasets["intel"]:
        key = (
            item["indicator_type"],
            item["indicator_value"],
        )

        if key in existing:
            current = existing[key]

            for field, value in item.items():
                setattr(current, field, value)

        else:
            records.append(item)

    bulk_insert(
        session,
        Intel,
        records,
    )

    result = session.execute(
        select(
            Intel.indicator_type,
            Intel.indicator_value,
            Intel.id,
        )
    )

    return {
        (indicator_type, indicator_value): intel_id
        for indicator_type, indicator_value, intel_id in result
    }


def load_indicators(
    session: Session,
    datasets: dict,
    email_map: dict[str, int],
    intel_map: dict[tuple[str, str], int],
    domain_map: dict[str, int],
) -> None:
    """Load enriched indicators and maintain relationships."""

    existing = defaultdict(deque)

    query = (
        select(Indicator)
        .where(Indicator.report_id.in_(list(email_map.values())))
        .order_by(Indicator.id)
    )

    for row in session.scalars(query):
        key = (
            row.report_id,
            row.indicator_type,
            row.indicator_value,
            row.source,
        )

        existing[key].append(row)

    records = []

    for item in datasets["indicators"]:
        report_id = email_map[item["message_id"]]

        indicator_type = item["indicator_type"]
        indicator_value = item["indicator_value"]

        key = (
            report_id,
            indicator_type,
            indicator_value,
            item["source"],
        )

        intel_id = None
        domain_age_id = None

        if item["is_blocklisted"]:
            intel_id = intel_map.get((indicator_type, indicator_value))

            if intel_id is None:
                raise ValueError(
                    "Blocklisted indicator has no matching threat intelligence record."
                )

        if indicator_type == "domain":
            domain_age_id = domain_map.get(indicator_value)

        values = {
            "report_id": report_id,
            "intel_id": intel_id,
            "domain_age_id": domain_age_id,
            "indicator_type": indicator_type,
            "indicator_value": indicator_value,
            "source": item["source"],
            "is_blocklisted": item["is_blocklisted"],
            "threat_category": item.get("threat_category"),
            "severity": item.get("severity"),
            "reputation_score": item.get("reputation_score"),
            "intel_source": item.get("intel_source"),
            "domain_age_days": item.get("domain_age_days"),
            "is_new_domain": item.get("is_new_domain"),
        }

        if existing[key]:
            current = existing[key].popleft()

            for field, value in values.items():
                setattr(current, field, value)

        else:
            records.append(values)

    if any(existing.values()):
        raise ValueError(
            "Existing indicators differ from the current "
            "dataset. Review the source data before reloading."
        )

    bulk_insert(
        session,
        Indicator,
        records,
    )


def load_verdicts(
    session: Session,
    datasets: dict,
    email_map: dict[str, int],
) -> None:
    """Load Gold email verdicts and risk scores."""

    existing = {row.report_id: row for row in session.scalars(select(Verdict))}

    records = []

    for item in datasets["verdicts"]:
        report_id = email_map[item["message_id"]]

        values = {
            "report_id": report_id,
            "risk_score": item["risk_score"],
            "verdict": item["verdict"],
            "severity": item["severity"],
            "blocklisted_types": item["blocklisted_types"],
            "youngest_domain_days": item.get("youngest_domain_days"),
            "promotional_subject": item["promotional_subject"],
            "points": item["points"],
        }

        if report_id in existing:
            current = existing[report_id]

            for field, value in values.items():
                setattr(current, field, value)

        else:
            records.append(values)

    bulk_insert(
        session,
        Verdict,
        records,
    )


def load_campaigns(
    session: Session,
    datasets: dict,
    email_map: dict[str, int],
) -> None:
    """Load campaign clusters and report associations."""

    existing = {row.campaign_id: row for row in session.scalars(select(Campaign))}

    records = []

    for item in datasets["campaigns"]:
        campaign_id = item["campaign_id"]

        values = {
            "campaign_id": campaign_id,
            "sender_domain": item["sender_domain"],
            "subject_pattern": item["subject_pattern"],
            "first_seen": parse_datetime(item["first_seen"]),
            "last_seen": parse_datetime(item["last_seen"]),
            "report_count": item["report_count"],
        }

        if campaign_id in existing:
            current = existing[campaign_id]

            for field, value in values.items():
                setattr(current, field, value)

        else:
            records.append(values)

    bulk_insert(
        session,
        Campaign,
        records,
    )

    campaign_map = {
        campaign_id: row_id
        for campaign_id, row_id in session.execute(
            select(
                Campaign.campaign_id,
                Campaign.id,
            )
        )
    }

    existing_links = {
        (campaign_id, report_id)
        for campaign_id, report_id in session.execute(
            select(
                CampaignReport.campaign_id,
                CampaignReport.report_id,
            )
        )
    }

    expected_links = set()

    for item in datasets["campaigns"]:
        campaign_id = campaign_map[item["campaign_id"]]

        for message_id in item["message_ids"]:
            report_id = email_map[message_id]

            expected_links.add((campaign_id, report_id))

    loaded_report_ids = set(email_map.values())

    previous_links = {link for link in existing_links if link[1] in loaded_report_ids}

    if previous_links - expected_links:
        raise ValueError(
            "Campaign membership has changed. Review existing campaign associations."
        )

    associations = [
        {
            "campaign_id": campaign_id,
            "report_id": report_id,
        }
        for campaign_id, report_id in sorted(expected_links - existing_links)
    ]

    bulk_insert(
        session,
        CampaignReport,
        associations,
    )


def load_pipeline_run(
    session: Session,
    datasets: dict,
) -> int:
    """Persist a pipeline execution report."""

    item = datasets["pipeline_run"]

    started_at = parse_datetime(item["started_at"])

    existing = session.scalar(
        select(PipelineRun).where(
            PipelineRun.started_at == started_at,
            PipelineRun.seed == item["seed"],
            PipelineRun.target_layer == item["target_layer"],
        )
    )

    if existing is not None:
        if existing.stages != item["stages"]:
            raise ValueError("Conflicting pipeline execution report.")

        return existing.id

    pipeline_run = PipelineRun(
        seed=item["seed"],
        target_layer=item["target_layer"],
        status=item["status"],
        started_at=started_at,
        finished_at=parse_datetime(item["finished_at"]),
        duration_seconds=item["duration_seconds"],
        completed_stages=item["completed_stages"],
        failed_stage=item.get("failed_stage"),
        stages=item["stages"],
    )

    session.add(pipeline_run)
    session.flush()

    return pipeline_run.id


def load_quality_results(
    session: Session,
    datasets: dict,
    pipeline_run_id: int,
) -> None:
    """Persist data quality checks for a pipeline run."""

    quality = datasets["quality_results"]

    checked_at = parse_datetime(quality["checked_at"])

    existing = {
        row.check_id: row
        for row in session.scalars(
            select(DataQualityResult).where(
                DataQualityResult.pipeline_run_id == pipeline_run_id
            )
        )
    }

    records = []

    for check in quality["checks"]:
        values = {
            "pipeline_run_id": pipeline_run_id,
            "check_id": check["check_id"],
            "name": check["name"],
            "source": check["source"],
            "checked": check["checked"],
            "failed": check["failed"],
            "sample_rows": check.get("sample_rows", []),
            "status": check["status"],
            "checked_at": checked_at,
        }

        if check["check_id"] in existing:
            current = existing[check["check_id"]]

            for field, value in values.items():
                setattr(current, field, value)

        else:
            records.append(values)

    bulk_insert(
        session,
        DataQualityResult,
        records,
    )


def load_all(
    session: Session,
    datasets: dict,
) -> int:
    """Load all datasets in foreign key dependency order."""

    print("1/8 Loading reported emails...")

    email_map = load_emails(
        session,
        datasets,
    )

    print("2/8 Loading domain ages...")

    domain_map = load_domain_ages(
        session,
        datasets,
    )

    print("3/8 Loading threat intelligence...")

    intel_map = load_intel(
        session,
        datasets,
    )

    print("4/8 Loading enriched indicators...")

    load_indicators(
        session,
        datasets,
        email_map,
        intel_map,
        domain_map,
    )

    print("5/8 Loading email verdicts...")

    load_verdicts(
        session,
        datasets,
        email_map,
    )

    print("6/8 Loading campaigns and associations...")

    load_campaigns(
        session,
        datasets,
        email_map,
    )

    print("7/8 Loading pipeline execution history...")

    pipeline_run_id = load_pipeline_run(
        session,
        datasets,
    )

    print("8/8 Loading data quality results...")

    load_quality_results(
        session,
        datasets,
        pipeline_run_id,
    )

    return pipeline_run_id
