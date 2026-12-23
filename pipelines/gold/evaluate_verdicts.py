import json
from collections import Counter
from pathlib import Path

# Project data directory
DATA = Path(__file__).resolve().parents[2] / "data"

# Classification categories
LABELS = ("phishing", "spam", "benign")


def ratio(a, b):
    """Calculate a percentage safely."""

    return round(100 * a / b, 2) if b else None


def evaluate(rows, truth):
    """Evaluate predicted email verdicts against ground truth."""

    # Map message IDs to predicted verdicts
    predictions = {r["message_id"]: r["verdict"] for r in rows}

    # Validate dataset integrity
    if not truth or len(predictions) != len(rows) or predictions.keys() != truth.keys():
        raise ValueError("Empty data, duplicate predictions or unmatched message IDs")

    # Initialise confusion matrix
    matrix = {a: dict.fromkeys(LABELS, 0) for a in LABELS}

    missed = Counter()

    # Compare predictions with actual labels
    for mid, prediction in predictions.items():
        actual = truth[mid]["label"]

        if actual not in LABELS or prediction not in LABELS:
            raise ValueError(f"Invalid label for {mid}")

        # Update confusion matrix
        matrix[actual][prediction] += 1

        # Track missed phishing campaigns
        if actual == "phishing" and prediction != actual:
            missed[truth[mid].get("campaign_id") or "ungrouped"] += 1

    # Calculate class-level metrics
    metrics = {}

    for label in LABELS:
        # True positives
        tp = matrix[label][label]

        # Actual number of emails in this class
        support = sum(matrix[label].values())

        # Predicted number of emails in this class
        predicted = sum(matrix[a][label] for a in LABELS)

        metrics[label] = {
            "support": support,
            "true_positives": tp,
            "false_positives": predicted - tp,
            "false_negatives": support - tp,
            "precision_pct": ratio(
                tp,
                predicted,
            ),
            "recall_pct": ratio(
                tp,
                support,
            ),
            "f1_pct": ratio(
                2 * tp,
                predicted + support,
            ),
        }

    # Generate evaluation report
    return {
        "reports": len(rows),
        "accuracy_pct": ratio(
            sum(matrix[a][a] for a in LABELS),
            len(rows),
        ),
        "confusion_matrix": matrix,
        "metrics": metrics,
        "missed_phishing_by_campaign": dict(sorted(missed.items())),
    }


if __name__ == "__main__":
    # Load Gold predictions
    gold = DATA / "gold" / "email_verdict_features.json"

    # Evaluation directory
    folder = DATA / "evaluation"

    rows = json.loads(gold.read_text(encoding="utf-8"))

    # Load ground-truth labels
    truth = json.loads((folder / "ground_truth.json").read_text(encoding="utf-8"))

    # Execute evaluation
    report = evaluate(rows, truth)

    # Save evaluation results
    output = folder / "verdict_metrics.json"

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    # Display evaluation results
    print(json.dumps(report, indent=2))

    print("Saved:", output)
