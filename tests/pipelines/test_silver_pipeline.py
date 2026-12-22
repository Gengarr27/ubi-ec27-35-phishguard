import json

import pandas as pd
import pytest

from pipelines.generators.generate_emails import generate
from pipelines.silver import silver_pipeline as sp


@pytest.fixture(scope="module")
def sample_emails():
    """Generate synthetic test data."""

    reports, _ = generate(42)

    return reports


@pytest.fixture
def pipeline_environment(tmp_path, monkeypatch, sample_emails):
    """Create isolated Bronze and Silver test directories."""

    bronze_dir = tmp_path / "bronze"
    silver_dir = tmp_path / "silver"

    bronze_dir.mkdir()
    silver_dir.mkdir()

    input_file = bronze_dir / "reported_emails.json"

    input_file.write_text(
        json.dumps(sample_emails),
        encoding="utf-8",
    )

    monkeypatch.setattr(sp, "BRONZE_DIR", bronze_dir)
    monkeypatch.setattr(sp, "SILVER_DIR", silver_dir)

    return bronze_dir, silver_dir


def test_load_bronze_data(pipeline_environment):

    emails = sp.load_bronze_data()

    assert isinstance(emails, list)
    assert len(emails) == 3000


def test_missing_bronze_file(tmp_path, monkeypatch):

    monkeypatch.setattr(sp, "BRONZE_DIR", tmp_path)

    with pytest.raises(FileNotFoundError):
        sp.load_bronze_data()


def test_empty_bronze_dataset(tmp_path, monkeypatch):

    input_file = tmp_path / "reported_emails.json"

    input_file.write_text("[]", encoding="utf-8")

    monkeypatch.setattr(sp, "BRONZE_DIR", tmp_path)

    with pytest.raises(ValueError):
        sp.load_bronze_data()


def test_email_transformation(sample_emails):

    dataframe = sp.transform_emails(sample_emails)

    assert isinstance(dataframe, pd.DataFrame)
    assert len(dataframe) == 3000


def test_duplicate_removal(sample_emails):

    duplicate_data = sample_emails + sample_emails[:100]

    dataframe = sp.transform_emails(duplicate_data)

    assert len(duplicate_data) == 3100
    assert len(dataframe) == 3000

    assert dataframe["message_id"].is_unique


def test_missing_message_id():

    invalid_email = [
        {
            "from": "user@office.example",
            "subject": "Test email",
        }
    ]

    with pytest.raises(ValueError):
        sp.transform_emails(invalid_email)


def test_required_silver_columns(sample_emails):

    dataframe = sp.transform_emails(sample_emails)

    required_columns = {
        "message_id",
        "sender",
        "sender_domain",
        "reply_to_domain",
        "subject",
        "urls",
        "url_domains",
        "url_count",
        "attachment_count",
        "attachment_hashes",
        "has_attachment",
        "has_url",
        "domain_mismatch",
        "received_hosts",
    }

    assert required_columns.issubset(dataframe.columns)


def test_indicator_extraction(sample_emails):

    dataframe = sp.transform_emails(sample_emails)

    indicators = sp.extract_indicators(dataframe)

    assert not indicators.empty

    assert set(indicators["indicator_type"]) == {
        "domain",
        "url",
        "sha256",
    }


def test_indicator_integrity(sample_emails):

    dataframe = sp.transform_emails(sample_emails)

    indicators = sp.extract_indicators(dataframe)

    assert indicators["message_id"].isin(dataframe["message_id"]).all()

    assert indicators["indicator_value"].notna().all()

    assert not indicators.duplicated().any()


def test_save_silver_data(
    pipeline_environment,
    sample_emails,
):

    _, silver_dir = pipeline_environment

    dataframe = sp.transform_emails(sample_emails)

    indicators = sp.extract_indicators(dataframe)

    sp.save_silver_data(dataframe, indicators)

    assert (silver_dir / "parsed_emails.json").exists()

    assert (silver_dir / "indicators.json").exists()


def test_complete_silver_pipeline(pipeline_environment):

    email_df, indicator_df = sp.run_silver_pipeline()

    assert len(email_df) == 3000

    assert email_df["message_id"].is_unique

    assert not indicator_df.empty

    assert email_df["url_count"].ge(0).all()

    assert email_df["attachment_count"].ge(0).all()


def test_pipeline_idempotency(pipeline_environment):

    _, silver_dir = pipeline_environment

    first_emails, first_indicators = sp.run_silver_pipeline()

    first_email_file = (silver_dir / "parsed_emails.json").read_bytes()

    first_indicator_file = (silver_dir / "indicators.json").read_bytes()

    second_emails, second_indicators = sp.run_silver_pipeline()

    pd.testing.assert_frame_equal(
        first_emails,
        second_emails,
    )

    pd.testing.assert_frame_equal(
        first_indicators,
        second_indicators,
    )

    assert first_email_file == (silver_dir / "parsed_emails.json").read_bytes()

    assert first_indicator_file == (silver_dir / "indicators.json").read_bytes()
