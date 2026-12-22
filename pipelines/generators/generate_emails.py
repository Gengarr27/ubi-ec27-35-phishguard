import argparse
import hashlib
import json
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path

# Project configuration
DATA = Path(__file__).resolve().parents[2] / "data"

START = datetime(2026, 12, 1, tzinfo=UTC)


# Synthetic email subjects
TOPICS = {
    "phishing": [
        "Account review",
        "Payroll notice",
        "Shared document",
    ],
    "spam": [
        "Weekend sale",
        "Travel discounts",
        "Prize promotion",
    ],
    "benign": [
        "Team meeting",
        "Project update",
        "Leave calendar",
    ],
}


def generate(seed):
    """Generate synthetic email reports and evaluation labels."""

    rng = random.Random(seed)

    # Create 24 planted phishing campaigns
    cases = [("phishing", i % 24) for i in range(1200)]

    # Add spam and benign emails
    cases += [("spam", None)] * 900
    cases += [("benign", None)] * 900

    # Randomise email ordering
    rng.shuffle(cases)

    reports = []
    truth = {}

    for number, (label, group) in enumerate(cases, 1):
        # Unique message identifier
        mid = f"<report-{number:04d}@mail.example>"

        # Synthetic employee
        user = f"user{rng.randrange(500):03d}@office.example"

        # Random timestamp within 14 days
        minute = rng.randrange(14 * 1440)

        topic = rng.choice(TOPICS[label])

        domain = f"vendor{rng.randrange(30)}.test"

        campaign = None

        # Create related phishing reports
        if group is not None:
            campaign = f"C{group + 1:02d}"

            domain = f"portal{group + 1}.test"

            topic = TOPICS[label][group % 3]

            minute = (group % 14) * 1440 + rng.randrange(360)

        elif label == "benign":
            domain = "office.example"

        # Generate email timestamps
        sent = START + timedelta(minutes=minute)

        reported = sent + timedelta(minutes=rng.randint(1, 180))

        # Generate synthetic URLs
        urls = []

        if campaign or rng.random() < 0.65:
            urls.append(f"https://{domain}/item/{number}")

        # Generate synthetic attachment metadata
        attachments = []

        if rng.random() < 0.3:
            content = (f"synthetic:{seed}:{campaign or mid}").encode()

            attachments.append(
                {
                    "filename": "notice.pdf",
                    "sha256": hashlib.sha256(content).hexdigest(),
                }
            )

        # Build raw email record
        reports.append(
            {
                "message_id": mid,
                "from": f"updates@{domain}",
                "reply_to": f"desk@{domain}",
                "to": user,
                "subject": (f"{topic} #{rng.randrange(100, 1000)}"),
                "body": (f"Simulation only. {topic}. " + " ".join(urls)),
                "urls": urls,
                "attachments": attachments,
                "received_headers": [
                    (f"from {domain} by mail.example; {sent.isoformat()}")
                ],
                "reported_by": user,
                "reported_at": reported.isoformat(),
            }
        )

        # Store correct labels separately
        truth[mid] = {
            "label": label,
            "campaign_id": campaign,
        }

    return reports, truth


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synthetic PhishGuard emails")

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
    )

    args = parser.parse_args()

    reports, truth = generate(args.seed)

    # Save Bronze data and evaluation data
    for name, rows in [
        ("bronze/reported_emails.json", reports),
        ("evaluation/ground_truth.json", truth),
    ]:
        path = DATA / name

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_text(
            json.dumps(rows, indent=2),
            encoding="utf-8",
        )

        print(f"{name}: {len(rows)} records")
