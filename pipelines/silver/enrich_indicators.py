import json
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

# Project data directory
DATA = Path(__file__).resolve().parents[2] / "data"


def read_json(path):
    """Read a JSON dataset."""

    return json.loads(path.read_text(encoding="utf-8"))


def enrich(indicators, emails, intel, ages):
    """Enrich Silver indicators with threat intelligence."""

    # Create threat intelligence lookup
    feed = {(i["indicator_type"], i["indicator_value"]): i for i in intel}

    # Create domain registration lookup
    registry = {a["domain"]: date.fromisoformat(a["registration_date"]) for a in ages}

    # Create email reporting date lookup
    dates = {e["message_id"]: date.fromisoformat(e["reported_at"][:10]) for e in emails}

    # Validate uniqueness of reference records
    if (
        len(feed) != len(intel)
        or len(registry) != len(ages)
        or len(dates) != len(emails)
    ):
        raise ValueError("Duplicate reference key or message ID")

    output = []

    for row in indicators:
        kind = row["indicator_type"]
        value = row["indicator_value"]

        # Match indicator against threat intelligence
        hit = feed.get((kind, value), {})

        # Retrieve email reporting date
        reported = dates[row["message_id"]]

        domain = None

        if kind == "domain":
            domain = value

        elif kind == "url":
            domain = urlsplit(value).hostname

        # Calculate domain age when email was reported
        registered = registry.get(domain)

        days = (reported - registered).days if registered else None

        if days is not None and days < 0:
            raise ValueError(f"Registration after report for {domain}")

        # Construct enriched record
        output.append(
            {
                **row,
                "is_blocklisted": hit.get("is_blocklisted", False),
                "threat_category": hit.get("threat_category"),
                "severity": hit.get("severity"),
                "reputation_score": hit.get("reputation_score"),
                "intel_source": hit.get("source"),
                "domain_age_days": days,
                "is_new_domain": (days <= 30 if days is not None else None),
            }
        )

    return output


def run():
    """Execute indicator enrichment."""

    silver = DATA / "silver"
    ref = DATA / "reference"

    rows = enrich(
        read_json(silver / "indicators.json"),
        read_json(silver / "parsed_emails.json"),
        read_json(ref / "threat_intel.json"),
        read_json(ref / "domain_age.json"),
    )

    # Save enriched indicators
    target = silver / "enriched_indicators.json"

    target.write_text(
        json.dumps(rows, indent=2),
        encoding="utf-8",
    )

    # Calculate statistics
    hits = [r for r in rows if r["is_blocklisted"]]

    print("Enriched rows:", len(rows))

    print("Matched rows:", len(hits))

    print(
        "Unique blocklist matches:",
        len(
            {
                (
                    r["indicator_type"],
                    r["indicator_value"],
                )
                for r in hits
            }
        ),
    )

    print(
        "Reports with matches:",
        len({r["message_id"] for r in hits}),
    )

    print("Saved:", target)


if __name__ == "__main__":
    run()
