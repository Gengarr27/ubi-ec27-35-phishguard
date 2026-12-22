import json
from datetime import date

import pytest

from pipelines.generators import generate_threat_intel as ti
from pipelines.generators.generate_emails import generate
from pipelines.silver import enrich_indicators as ei
from pipelines.silver import silver_pipeline as sp


@pytest.fixture(scope="module")
def dataset():
    """Generate independent test datasets."""

    emails, _ = generate(42)

    parsed = sp.transform_emails(emails)

    indicators = sp.extract_indicators(parsed)

    return (
        parsed.to_dict(orient="records"),
        indicators.to_dict(orient="records"),
    )


@pytest.fixture(scope="module")
def reference_data(dataset):

    _, indicators = dataset

    domains = ti.extract_unique_domains(indicators)

    ages = ti.generate_domain_age(domains, seed=42)

    intel = ti.generate_threat_intel(
        indicators,
        seed=42,
    )

    return ages, intel


@pytest.fixture(scope="module")
def enriched_data(dataset, reference_data):

    emails, indicators = dataset

    ages, intel = reference_data

    return ei.enrich(
        indicators,
        emails,
        intel,
        ages,
    )


def test_unique_domains(dataset):

    _, indicators = dataset

    domains = ti.extract_unique_domains(indicators)

    assert len(domains) == 55

    assert len(domains) == len(set(domains))


def test_domain_age_count(reference_data):

    ages, _ = reference_data

    assert len(ages) == 55


def test_valid_domain_ages(reference_data):

    ages, _ = reference_data

    for record in ages:
        registered = date.fromisoformat(record["registration_date"])

        reference = date.fromisoformat(record["reference_date"])

        assert record["domain_age_days"] >= 0

        assert (reference - registered).days == record["domain_age_days"]


def test_new_domain_flag(reference_data):

    ages, _ = reference_data

    for record in ages:
        assert record["is_new_domain"] == (record["domain_age_days"] <= 30)


def test_blocklist_count(reference_data):

    _, intel = reference_data

    assert len(intel) == 216


def test_blocklist_distribution(reference_data):

    _, intel = reference_data

    domains = [row for row in intel if row["indicator_type"] == "domain"]

    urls = [row for row in intel if row["indicator_type"] == "url"]

    hashes = [row for row in intel if row["indicator_type"] == "sha256"]

    assert len(domains) == 16
    assert len(urls) == 189
    assert len(hashes) == 11


def test_reputation_score_range(reference_data):

    _, intel = reference_data

    for record in intel:
        assert 0 <= record["reputation_score"] <= 100


def test_valid_severity(reference_data):

    _, intel = reference_data

    valid_severities = {
        "low",
        "medium",
        "high",
        "critical",
    }

    for record in intel:
        assert record["severity"] in valid_severities


def test_blocklist_uniqueness(reference_data):

    _, intel = reference_data

    keys = [
        (
            record["indicator_type"],
            record["indicator_value"],
        )
        for record in intel
    ]

    assert len(keys) == len(set(keys))


def test_threat_intel_reproducibility(dataset):

    _, indicators = dataset

    first = ti.generate_threat_intel(
        indicators,
        seed=42,
    )

    second = ti.generate_threat_intel(
        indicators,
        seed=42,
    )

    assert first == second


def test_domain_age_reproducibility(dataset):

    _, indicators = dataset

    domains = ti.extract_unique_domains(indicators)

    first = ti.generate_domain_age(domains, seed=42)

    second = ti.generate_domain_age(domains, seed=42)

    assert first == second


def test_enrichment_count(dataset, enriched_data):

    _, indicators = dataset

    assert len(enriched_data) == len(indicators)

    assert len(enriched_data) == 14641


def test_known_threat_detection(enriched_data):

    matches = [row for row in enriched_data if row["is_blocklisted"]]

    assert len(matches) == 3554


def test_affected_email_count(enriched_data):

    affected_emails = {
        row["message_id"] for row in enriched_data if row["is_blocklisted"]
    }

    assert len(affected_emails) == 800


def test_unknown_indicator_handling(enriched_data):

    unknown = [row for row in enriched_data if not row["is_blocklisted"]]

    assert len(unknown) > 0

    for row in unknown:
        assert row["threat_category"] is None
        assert row["severity"] is None
        assert row["reputation_score"] is None
        assert row["intel_source"] is None


def test_enrichment_preserves_original_data(
    dataset,
    enriched_data,
):

    _, indicators = dataset

    for original, enriched in zip(
        indicators,
        enriched_data,
        strict=True,
    ):
        for key, value in original.items():
            assert enriched[key] == value


def test_duplicate_reference_rejection(
    dataset,
    reference_data,
):

    emails, indicators = dataset

    ages, intel = reference_data

    duplicate_intel = intel + [intel[0]]

    with pytest.raises(ValueError):
        ei.enrich(
            indicators,
            emails,
            duplicate_intel,
            ages,
        )


def test_invalid_registration_date():

    indicators = [
        {
            "message_id": "TEST-001",
            "indicator_type": "domain",
            "indicator_value": "office.example",
            "source": "sender_domain",
        }
    ]

    emails = [
        {
            "message_id": "TEST-001",
            "reported_at": "2026-12-01T10:00:00+00:00",
        }
    ]

    ages = [
        {
            "domain": "office.example",
            "registration_date": "2026-12-10",
        }
    ]

    with pytest.raises(ValueError):
        ei.enrich(
            indicators,
            emails,
            [],
            ages,
        )


def test_missing_indicator_file(tmp_path, monkeypatch):

    monkeypatch.setattr(
        ti,
        "SILVER_DIR",
        tmp_path,
    )

    with pytest.raises(FileNotFoundError):
        ti.load_indicators()


def test_empty_indicator_file(tmp_path, monkeypatch):

    file = tmp_path / "indicators.json"

    file.write_text("[]", encoding="utf-8")

    monkeypatch.setattr(
        ti,
        "SILVER_DIR",
        tmp_path,
    )

    with pytest.raises(ValueError):
        ti.load_indicators()


def test_complete_threat_intelligence_pipeline(
    tmp_path,
    monkeypatch,
    dataset,
):

    emails, indicators = dataset

    silver_dir = tmp_path / "silver"

    reference_dir = tmp_path / "reference"

    silver_dir.mkdir()

    monkeypatch.setattr(
        ti,
        "SILVER_DIR",
        silver_dir,
    )

    monkeypatch.setattr(
        ti,
        "REFERENCE_DIR",
        reference_dir,
    )

    monkeypatch.setattr(
        ei,
        "DATA",
        tmp_path,
    )

    (silver_dir / "indicators.json").write_text(
        json.dumps(indicators),
        encoding="utf-8",
    )

    (silver_dir / "parsed_emails.json").write_text(
        json.dumps(emails),
        encoding="utf-8",
    )

    ti.run_threat_intel_generator(seed=42)

    ei.run()

    assert (reference_dir / "domain_age.json").exists()

    assert (reference_dir / "threat_intel.json").exists()

    output_file = silver_dir / "enriched_indicators.json"

    assert output_file.exists()

    first_output = output_file.read_bytes()

    records = json.loads(first_output)

    assert len(records) == len(indicators)

    # Verify repeatable execution
    ti.run_threat_intel_generator(seed=42)

    ei.run()

    assert output_file.read_bytes() == first_output
