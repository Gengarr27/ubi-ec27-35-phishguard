"""Execute the PhishGuard PostgreSQL loading pipeline."""

from time import perf_counter

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from backend.app.database.session import (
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
from pipelines.loaders.data_reader import load_datasets
from pipelines.loaders.database_loader import load_all

TABLES = {
    "reported_emails": ReportedEmail,
    "indicators": Indicator,
    "intel": Intel,
    "domain_ages": DomainAge,
    "verdicts": Verdict,
    "campaigns": Campaign,
    "campaign_reports": CampaignReport,
    "pipeline_runs": PipelineRun,
    "data_quality_results": DataQualityResult,
}


def get_record_counts(
    session: Session,
) -> dict[str, int]:
    """Return record counts for loaded tables."""

    counts = {}

    for name, model in TABLES.items():
        counts[name] = session.scalar(select(func.count()).select_from(model))

    return counts


def validate_loaded_records(
    session: Session,
    datasets: dict,
    pipeline_run_id: int,
) -> None:
    """Validate loaded record counts for the imported dataset."""

    message_ids = [item["message_id"] for item in datasets["parsed_emails"]]

    campaign_ids = [item["campaign_id"] for item in datasets["campaigns"]]

    report_ids = select(ReportedEmail.id).where(
        ReportedEmail.message_id.in_(message_ids)
    )

    campaign_row_ids = select(Campaign.id).where(Campaign.campaign_id.in_(campaign_ids))

    expected = {
        "reported_emails": len(datasets["parsed_emails"]),
        "indicators": len(datasets["indicators"]),
        "verdicts": len(datasets["verdicts"]),
        "campaigns": len(datasets["campaigns"]),
        "campaign_reports": sum(
            len(row["message_ids"]) for row in datasets["campaigns"]
        ),
        "data_quality_results": len(datasets["quality_results"]["checks"]),
    }

    queries = {
        "reported_emails": select(func.count())
        .select_from(ReportedEmail)
        .where(ReportedEmail.message_id.in_(message_ids)),
        "indicators": select(func.count())
        .select_from(Indicator)
        .where(Indicator.report_id.in_(report_ids)),
        "verdicts": select(func.count())
        .select_from(Verdict)
        .where(Verdict.report_id.in_(report_ids)),
        "campaigns": select(func.count())
        .select_from(Campaign)
        .where(Campaign.campaign_id.in_(campaign_ids)),
        "campaign_reports": select(func.count())
        .select_from(CampaignReport)
        .where(CampaignReport.campaign_id.in_(campaign_row_ids)),
        "data_quality_results": select(func.count())
        .select_from(DataQualityResult)
        .where(DataQualityResult.pipeline_run_id == pipeline_run_id),
    }

    for name, query in queries.items():
        actual = session.scalar(query)

        if actual != expected[name]:
            raise ValueError(
                f"Record count mismatch for {name}. "
                f"Expected {expected[name]}, "
                f"received {actual}."
            )


def run() -> dict[str, int]:
    """Execute the database loader in a single transaction."""

    start_time = perf_counter()

    print("=" * 60)
    print("PHISHGUARD DATABASE LOADER")
    print("=" * 60)

    print("\nReading and validating datasets...")

    datasets = load_datasets()

    print("Dataset validation: PASS")

    session_factory = get_session_factory()

    with session_factory.begin() as session:
        # Prevent two loader instances from writing simultaneously.
        session.execute(text("SELECT pg_advisory_xact_lock(270035)"))

        print("\nDatabase connection: PASS")

        print("\nStarting database transaction...")

        pipeline_run_id = load_all(
            session,
            datasets,
        )

        session.flush()

        validate_loaded_records(
            session,
            datasets,
            pipeline_run_id,
        )

        counts = get_record_counts(session)

        print("\nRecord validation: PASS")

    duration = perf_counter() - start_time

    print("\nDatabase transaction committed.")

    print("\n" + "=" * 60)
    print("DATABASE LOADING SUMMARY")
    print("=" * 60)

    for table, count in counts.items():
        print(f"{table:<30} {count:>10,}")

    print("-" * 60)

    print(f"{'Total stored records':<30} {sum(counts.values()):>10,}")

    print(f"\nPipeline run ID: {pipeline_run_id}")

    print(f"Execution time: {duration:.2f} seconds")

    print("Overall status: PASS")

    print("=" * 60)

    return counts


if __name__ == "__main__":
    run()
