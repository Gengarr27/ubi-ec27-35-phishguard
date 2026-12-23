import pytest

from pipelines.gold.evaluate_verdicts import evaluate
from pipelines.gold.verdicts import score_email


def signal(kind="domain", blocked=False, age=None):
    """Create a synthetic indicator for testing."""

    return {
        "indicator_type": kind,
        "is_blocklisted": blocked,
        "domain_age_days": age,
    }


def score(
    rows,
    subject="Team meeting",
    link=False,
    mismatch=False,
):
    """Create a synthetic email and calculate its score."""

    email = {
        "message_id": "M1",
        "subject": subject,
        "has_url": link,
        "domain_mismatch": mismatch,
    }

    return score_email(email, rows)


@pytest.mark.parametrize(
    "kind, expected",
    [
        ("domain", 60),
        ("url", 70),
        ("sha256", 85),
    ],
)
def test_blocklist_weights(kind, expected):

    result = score([signal(kind, True)])

    assert result["risk_score"] == expected

    assert result["verdict"] == "phishing"


def test_repeated_domain_counts_once():

    row = signal("domain", True)

    assert score([row] * 4)["risk_score"] == 60


def test_cap_and_evidence():

    result = score(
        [
            signal("domain", True),
            signal("sha256", True),
        ]
    )

    assert sum(result["points"].values()) == 145

    assert result["risk_score"] == 100

    assert result["severity"] == "critical"


def test_age_boundary():

    assert score([signal(age=30)])["risk_score"] == 20

    assert score([signal(age=31)])["risk_score"] == 0

    assert score([signal()])["risk_score"] == 0


def test_phishing_threshold():

    result = score(
        [signal(age=30)],
        "Account notice",
        link=True,
    )

    assert result["risk_score"] == 50

    assert result["verdict"] == "phishing"

    assert result["severity"] == "high"


def test_mismatch():

    result = score([], mismatch=True)

    assert result["risk_score"] == 25

    assert result["severity"] == "medium"


def test_promotion_and_precedence():

    assert (
        score(
            [],
            "Weekend sale",
        )["verdict"]
        == "spam"
    )

    result = score(
        [signal("url", True)],
        "Weekend sale",
        link=True,
    )

    assert result["verdict"] == "phishing"

    assert result["severity"] == "critical"


def test_benign():

    result = score([signal(age=500)])

    assert result["verdict"] == "benign"

    assert result["risk_score"] == 0


def test_metrics_by_id():

    truth = {
        "A": {
            "label": "phishing",
            "campaign_id": "demo",
        },
        "B": {
            "label": "benign",
        },
        "C": {
            "label": "phishing",
        },
    }

    rows = [
        {
            "message_id": "C",
            "verdict": "phishing",
        },
        {
            "message_id": "A",
            "verdict": "benign",
        },
        {
            "message_id": "B",
            "verdict": "benign",
        },
    ]

    report = evaluate(rows, truth)

    assert report["accuracy_pct"] == 66.67

    assert report["metrics"]["phishing"]["recall_pct"] == 50

    assert report["metrics"]["phishing"]["precision_pct"] == 100

    assert report["metrics"]["phishing"]["f1_pct"] == 66.67

    assert report["missed_phishing_by_campaign"] == {"demo": 1}


def test_reject_duplicate_or_wrong_ids():

    row = {
        "message_id": "A",
        "verdict": "benign",
    }

    with pytest.raises(ValueError):
        evaluate(
            [row, row],
            {"A": {"label": "benign"}},
        )

    with pytest.raises(ValueError):
        evaluate(
            [row],
            {"B": {"label": "benign"}},
        )
