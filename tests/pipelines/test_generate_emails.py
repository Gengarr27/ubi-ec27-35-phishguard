import re
from collections import Counter
from datetime import datetime
from urllib.parse import urlparse

import pytest

from pipelines.generators.generate_emails import generate


@pytest.fixture(scope="module")
def dataset():
    return generate(42)


def test_email_count(dataset):
    reports, truth = dataset

    assert len(reports) == 3000
    assert len(truth) == 3000


def test_unique_message_ids(dataset):
    reports, _ = dataset

    ids = [email["message_id"] for email in reports]

    assert len(ids) == len(set(ids))


def test_category_distribution(dataset):
    _, truth = dataset

    counts = Counter(record["label"] for record in truth.values())

    assert counts == {
        "phishing": 1200,
        "spam": 900,
        "benign": 900,
    }


def test_required_fields(dataset):
    reports, _ = dataset

    required_fields = {
        "message_id",
        "from",
        "reply_to",
        "to",
        "subject",
        "body",
        "urls",
        "attachments",
        "received_headers",
        "reported_by",
        "reported_at",
    }

    for email in reports:
        assert required_fields.issubset(email.keys())


def test_reserved_email_domains(dataset):
    reports, _ = dataset

    for email in reports:
        for field in [
            "from",
            "reply_to",
            "to",
            "reported_by",
        ]:
            domain = email[field].split("@")[-1]

            assert domain.endswith((".test", ".example"))


def test_reserved_urls(dataset):
    reports, _ = dataset

    for email in reports:
        for url in email["urls"]:
            parsed = urlparse(url)

            assert parsed.scheme == "https"
            assert parsed.hostname is not None

            assert parsed.hostname.endswith((".test", ".example"))


def test_attachment_hashes(dataset):
    reports, _ = dataset

    for email in reports:
        for attachment in email["attachments"]:
            hash_value = attachment["sha256"]

            assert re.fullmatch(
                r"[a-f0-9]{64}",
                hash_value,
            )


def test_campaign_count(dataset):
    _, truth = dataset

    campaigns = Counter(
        record["campaign_id"]
        for record in truth.values()
        if record["campaign_id"] is not None
    )

    assert len(campaigns) == 24

    assert all(count == 50 for count in campaigns.values())


def test_reproducibility():
    reports1, truth1 = generate(42)
    reports2, truth2 = generate(42)

    assert reports1 == reports2
    assert truth1 == truth2


def test_different_seeds():
    reports1, _ = generate(42)
    reports2, _ = generate(99)

    assert reports1 != reports2


def test_no_label_leakage(dataset):
    reports, truth = dataset

    for email in reports:
        assert "label" not in email
        assert "campaign_id" not in email
        assert email["message_id"] in truth


def test_valid_timestamps(dataset):
    reports, _ = dataset

    for email in reports:
        timestamp = datetime.fromisoformat(email["reported_at"])

        assert timestamp.tzinfo is not None
