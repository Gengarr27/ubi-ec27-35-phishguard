import json
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"


def evaluate(clusters, truth):
    """Evaluate predicted clusters against planted campaigns."""

    planted = defaultdict(set)

    # Reconstruct original campaign memberships
    for mid, row in truth.items():
        if row["campaign_id"]:
            planted[row["campaign_id"]].add(mid)

    if not planted:
        raise ValueError("No planted campaigns")

    seen = set()

    predicted = set()

    # Validate predicted campaign memberships
    for campaign in clusters:
        ids = frozenset(campaign["message_ids"])

        if (
            not ids
            or len(ids) != len(campaign["message_ids"])
            or ids & seen
            or not ids <= truth.keys()
        ):
            raise ValueError("Invalid or overlapping cluster members")

        seen.update(ids)

        predicted.add(ids)

    # Identify campaigns without an exact match
    missed = [
        campaign_id
        for campaign_id, members in planted.items()
        if frozenset(members) not in predicted
    ]

    hits = len(planted) - len(missed)

    # Generate evaluation metrics
    return {
        "planted": len(planted),
        "predicted": len(predicted),
        "exact_matches": hits,
        "recovery_pct": round(
            100 * hits / len(planted),
            2,
        ),
        "precision_pct": (
            round(
                100 * hits / len(predicted),
                2,
            )
            if predicted
            else None
        ),
        "unmatched_predictions": (len(predicted) - hits),
        "missed_campaigns": sorted(missed),
        "meets_80_pct": (hits / len(planted) >= 0.8),
    }


if __name__ == "__main__":
    folder = DATA / "evaluation"

    gold = DATA / "gold" / "campaign_clusters.json"

    # Load predicted campaigns
    clusters = json.loads(gold.read_text(encoding="utf-8"))

    # Load ground truth independently
    truth = json.loads((folder / "ground_truth.json").read_text(encoding="utf-8"))

    # Execute evaluation
    report = json.dumps(
        evaluate(clusters, truth),
        indent=2,
    )

    # Save evaluation report
    (folder / "campaign_metrics.json").write_text(
        report,
        encoding="utf-8",
    )

    print(report)
