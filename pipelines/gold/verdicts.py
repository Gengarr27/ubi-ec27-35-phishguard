import json
import re
from collections import Counter, defaultdict
from pathlib import Path

# Project data directory
DATA = Path(__file__).resolve().parents[2] / "data"


# Sensitive subject terminology
SENSITIVE = re.compile(
    r"\b(account|password|payroll|invoice|verification)\b",
    re.IGNORECASE,
)


# Promotional subject terminology
PROMO = re.compile(
    r"\b(sale|discounts?|promotion|offers?|prize)\b",
    re.IGNORECASE,
)


def score_email(email, rows):
    """Calculate an explainable risk score for an email."""

    # Identify distinct blocklisted indicator types
    hits = {r["indicator_type"] for r in rows if r["is_blocklisted"]}

    # Extract available domain ages
    ages = [r["domain_age_days"] for r in rows if r["domain_age_days"] is not None]

    youngest = min(ages, default=None)

    subject = email["subject"]

    promo = bool(PROMO.search(subject))

    # Store individual risk contributions
    points = {}

    # Rule 1 - Blocklisted attachment
    if "sha256" in hits:
        points["Blocklisted attachment"] = 85

    # Rule 2 - Blocklisted URL
    if "url" in hits:
        points["Blocklisted URL"] = 70

    # Rule 3 - Blocklisted domain
    if "domain" in hits:
        points["Blocklisted domain"] = 60

    # Rule 4 - Recently registered domain
    if youngest is not None and youngest <= 30:
        points["Domain at most 30 days old"] = 20

    # Rule 5 - Sender and reply-to mismatch
    if email["domain_mismatch"]:
        points["Reply-to domain differs"] = 25

    # Rule 6 - Presence of a URL
    if email["has_url"]:
        points["Contains a link"] = 10

    # Rule 7 - Sensitive subject terminology
    if SENSITIVE.search(subject):
        points["Sensitive subject term"] = 20

    # Cap risk score at 100
    score = min(100, sum(points.values()))

    # Determine email verdict
    if score >= 50:
        verdict = "phishing"

    elif promo:
        verdict = "spam"

    else:
        verdict = "benign"

    # Determine severity
    if score >= 80:
        severity = "critical"

    elif score >= 50:
        severity = "high"

    elif score >= 25:
        severity = "medium"

    else:
        severity = "low"

    # Create Gold record
    return {
        "message_id": email["message_id"],
        "risk_score": score,
        "verdict": verdict,
        "severity": severity,
        "blocklisted_types": sorted(hits),
        "youngest_domain_days": youngest,
        "promotional_subject": promo,
        "points": points,
    }


def run():
    """Generate the Gold email verdict dataset."""

    def load(name):
        return json.loads((DATA / "silver" / name).read_text(encoding="utf-8"))

    # Load Silver datasets
    emails = load("parsed_emails.json")

    groups = defaultdict(list)

    # Group indicators by message ID
    for row in load("enriched_indicators.json"):
        groups[row["message_id"]].append(row)

    # Validate message ID integrity
    ids = {email["message_id"] for email in emails}

    if not emails or len(ids) != len(emails) or set(groups) != ids:
        raise ValueError("Check Silver IDs and rerun enrichment")

    # Calculate verdicts
    results = [
        score_email(
            email,
            groups[email["message_id"]],
        )
        for email in emails
    ]

    # Create Gold output directory
    target = DATA / "gold" / "email_verdict_features.json"

    target.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Save Gold dataset
    target.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )

    # Display results
    print("Gold rows:", len(results))

    print(
        "Verdicts:",
        Counter(row["verdict"] for row in results),
    )

    print(
        "Severity distribution:",
        Counter(row["severity"] for row in results),
    )

    print("Saved:", target)


if __name__ == "__main__":
    run()
