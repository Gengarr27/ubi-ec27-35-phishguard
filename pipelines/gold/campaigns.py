import json
import re
from collections import defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

# Project data directory
DATA = Path(__file__).resolve().parents[2] / "data"


def cluster(emails):
    """Group related email reports into candidate campaigns."""

    groups = defaultdict(list)

    for row in emails:
        domain = row["sender_domain"]

        # Remove trailing reference numbers
        subject = re.sub(
            r"\s*#\d+$",
            "",
            row["subject"].strip(),
        ).casefold()

        # Identify the reporter's internal domain
        internal = row["reported_by"].rsplit("@", 1)[-1].lower()

        # Group eligible external reports
        if domain and domain != internal and subject:
            groups[domain, subject].append(
                (
                    datetime.fromisoformat(row["reported_at"]),
                    row["message_id"],
                )
            )

    clusters = []

    # Process each domain and subject group
    for (domain, subject), events in sorted(groups.items()):
        # Sort reports chronologically
        events.sort()

        start = 0

        while start < len(events):
            end = start + 1

            # Fixed 12-hour reporting window
            cutoff = events[start][0] + timedelta(hours=12)

            while end < len(events) and events[end][0] <= cutoff:
                end += 1

            batch = events[start:end]

            start = end

            # Ignore small groups
            if len(batch) < 5:
                continue

            # Extract message IDs
            ids = [mid for _, mid in batch]

            # Generate reproducible campaign ID
            digest = sha256(json.dumps(ids).encode()).hexdigest()[:16]

            clusters.append(
                {
                    "campaign_id": f"CMP-{digest}",
                    "sender_domain": domain,
                    "subject_pattern": subject,
                    "first_seen": (batch[0][0].isoformat()),
                    "last_seen": (batch[-1][0].isoformat()),
                    "report_count": len(ids),
                    "message_ids": ids,
                }
            )

    return clusters


if __name__ == "__main__":
    # Load Silver email records
    source = DATA / "silver" / "parsed_emails.json"

    rows = json.loads(source.read_text(encoding="utf-8"))

    # Execute clustering
    results = cluster(rows)

    # Save Gold campaign dataset
    path = DATA / "gold" / "campaign_clusters.json"

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )

    # Display results
    print("Candidate clusters:", len(results))

    print(
        "Grouped reports:",
        sum(c["report_count"] for c in results),
    )

    print("Saved:", path)
