"""Read and validate PhishGuard pipeline datasets."""

import json
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"


DATASET_FILES = {
    "bronze_emails": "bronze/reported_emails.json",
    "parsed_emails": "silver/parsed_emails.json",
    "indicators": "silver/enriched_indicators.json",
    "intel": "reference/threat_intel.json",
    "domain_ages": "reference/domain_age.json",
    "verdicts": "gold/email_verdict_features.json",
    "campaigns": "gold/campaign_clusters.json",
    "quality_results": "quality/results.json",
    "pipeline_run": "quality/pipeline_run.json",
}


def read_json(file_path: Path) -> Any:
    """Read a JSON file and reject missing or empty files."""

    if not file_path.is_file():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON file: {file_path}") from exc

    if not data:
        raise ValueError(f"Dataset is empty: {file_path}")

    return data


def validate_records(
    records: list[dict],
    required_fields: set[str],
    dataset_name: str,
) -> None:
    """Validate the structure of dataset records."""

    if not isinstance(records, list):
        raise TypeError(f"{dataset_name} must contain a list.")

    if not records:
        raise ValueError(f"{dataset_name} contains no records.")

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise TypeError(f"{dataset_name} record {index} is invalid.")

        missing = required_fields - record.keys()

        if missing:
            raise ValueError(
                f"{dataset_name} record {index} is missing fields: {sorted(missing)}"
            )


def validate_unique_ids(
    records: list[dict],
    field: str,
    dataset_name: str,
) -> set[str]:
    """Reject duplicate or missing identifiers."""

    identifiers = set()

    for record in records:
        value = record.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid {field} in {dataset_name}.")

        if value in identifiers:
            raise ValueError(f"Duplicate {field} in {dataset_name}: {value}")

        identifiers.add(value)

    return identifiers


def validate_datasets(
    datasets: dict[str, Any],
) -> None:
    """Validate dataset structure and cross-dataset integrity."""

    required_fields = {
        "bronze_emails": {
            "message_id",
            "subject",
            "body",
        },
        "parsed_emails": {
            "message_id",
            "sender",
            "sender_domain",
            "subject",
            "reported_by",
            "reported_at",
            "received_hosts",
            "urls",
            "url_domains",
            "attachment_hashes",
            "url_count",
            "attachment_count",
            "has_url",
            "has_attachment",
            "domain_mismatch",
        },
        "indicators": {
            "message_id",
            "indicator_type",
            "indicator_value",
            "source",
            "is_blocklisted",
        },
        "intel": {
            "indicator_type",
            "indicator_value",
            "is_blocklisted",
            "threat_category",
            "severity",
            "reputation_score",
            "source",
        },
        "domain_ages": {
            "domain",
            "registration_date",
            "reference_date",
            "domain_age_days",
            "is_new_domain",
            "source",
        },
        "verdicts": {
            "message_id",
            "risk_score",
            "verdict",
            "severity",
            "blocklisted_types",
            "promotional_subject",
            "points",
        },
        "campaigns": {
            "campaign_id",
            "sender_domain",
            "subject_pattern",
            "first_seen",
            "last_seen",
            "report_count",
            "message_ids",
        },
    }

    for name, fields in required_fields.items():
        validate_records(
            datasets[name],
            fields,
            name,
        )

    bronze_ids = validate_unique_ids(
        datasets["bronze_emails"],
        "message_id",
        "bronze_emails",
    )

    parsed_ids = validate_unique_ids(
        datasets["parsed_emails"],
        "message_id",
        "parsed_emails",
    )

    verdict_ids = validate_unique_ids(
        datasets["verdicts"],
        "message_id",
        "verdicts",
    )

    validate_unique_ids(
        datasets["campaigns"],
        "campaign_id",
        "campaigns",
    )

    validate_unique_ids(
        datasets["domain_ages"],
        "domain",
        "domain_ages",
    )

    if bronze_ids != parsed_ids:
        raise ValueError("Bronze and Silver message IDs do not match.")

    if parsed_ids != verdict_ids:
        raise ValueError("Silver and Gold message IDs do not match.")

    for indicator in datasets["indicators"]:
        if indicator["message_id"] not in parsed_ids:
            raise ValueError("Indicator references an unknown email.")

    intel_keys = set()

    for record in datasets["intel"]:
        key = (
            record["indicator_type"],
            record["indicator_value"],
        )

        if key in intel_keys:
            raise ValueError("Duplicate threat intelligence record.")

        intel_keys.add(key)

    for campaign in datasets["campaigns"]:
        message_ids = campaign["message_ids"]

        if not isinstance(message_ids, list):
            raise TypeError("Campaign message IDs must be a list.")

        if len(message_ids) != campaign["report_count"]:
            raise ValueError("Campaign report count mismatch.")

        if len(message_ids) != len(set(message_ids)):
            raise ValueError("Campaign contains duplicate email IDs.")

        if not set(message_ids).issubset(parsed_ids):
            raise ValueError("Campaign references unknown emails.")

    quality = datasets["quality_results"]

    if not isinstance(quality, dict):
        raise TypeError("Invalid quality results format.")

    if quality.get("status") != "PASS":
        raise ValueError("Data quality validation has not passed.")

    validate_records(
        quality.get("checks", []),
        {
            "check_id",
            "name",
            "source",
            "checked",
            "failed",
            "status",
        },
        "quality_checks",
    )

    check_ids = validate_unique_ids(
        quality["checks"],
        "check_id",
        "quality_checks",
    )

    expected_checks = {f"DQ{number:02d}" for number in range(1, 9)}

    if not expected_checks.issubset(check_ids):
        raise ValueError("Required data quality checks are missing.")

    for check in quality["checks"]:
        if check["status"] != "PASS" or check["failed"] != 0:
            raise ValueError(f"Quality check failed: {check['check_id']}")

    pipeline_run = datasets["pipeline_run"]

    if not isinstance(pipeline_run, dict):
        raise TypeError("Invalid pipeline execution report.")

    if pipeline_run.get("status") != "PASS":
        raise ValueError("Pipeline execution was unsuccessful.")

    if pipeline_run.get("target_layer") != "gold":
        raise ValueError("A complete Gold pipeline execution is required.")


def load_datasets(
    data_dir: Path = DATA_DIR,
) -> dict[str, Any]:
    """Load and validate all required datasets."""

    datasets = {}

    for name, relative_path in DATASET_FILES.items():
        file_path = data_dir / relative_path

        datasets[name] = read_json(file_path)

    validate_datasets(datasets)

    return datasets


def main() -> None:
    """Display validated dataset statistics."""

    print("Starting dataset validation...")

    datasets = load_datasets()

    print("\nDataset statistics")
    print("-" * 50)

    for name, data in datasets.items():
        if isinstance(data, list):
            print(f"{name}: {len(data)} records")

        elif name == "quality_results":
            print(f"{name}: {len(data['checks'])} checks")

        elif name == "pipeline_run":
            print(f"{name}: {data['status']}")

    associations = sum(
        len(campaign["message_ids"]) for campaign in datasets["campaigns"]
    )

    print(f"campaign_associations: {associations}")

    print("-" * 50)
    print("Dataset validation completed successfully.")


if __name__ == "__main__":
    main()
