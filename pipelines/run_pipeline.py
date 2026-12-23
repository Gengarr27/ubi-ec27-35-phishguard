import argparse
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

# Project directories
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"

REPORT_DIR = DATA_DIR / "quality"


def execute_stage(name, module, arguments=None):
    """Execute a pipeline stage and measure execution time."""

    print("\n" + "=" * 60, flush=True)
    print(f"Starting: {name}", flush=True)
    print("=" * 60, flush=True)

    command = [
        sys.executable,
        "-m",
        module,
    ]

    if arguments:
        command.extend(arguments)

    start = perf_counter()

    result = subprocess.run(
        command,
        cwd=BASE_DIR,
        check=False,
    )

    duration = round(
        perf_counter() - start,
        2,
    )

    status = "PASS" if result.returncode == 0 else "FAIL"

    print(
        f"{name}: {status} ({duration} seconds)",
        flush=True,
    )

    return {
        "stage": name,
        "module": module,
        "status": status,
        "duration_seconds": duration,
        "exit_code": result.returncode,
    }


def build_stages(seed):
    """Define pipeline execution order."""

    return [
        (
            "Synthetic Email Generation",
            "pipelines.generators.generate_emails",
            ["--seed", str(seed)],
        ),
        (
            "Silver Transformation",
            "pipelines.silver.silver_pipeline",
            [],
        ),
        (
            "Data Quality Validation",
            "pipelines.quality.checks",
            [],
        ),
        (
            "Threat Intelligence Generation",
            "pipelines.generators.generate_threat_intel",
            ["--seed", str(seed)],
        ),
        (
            "Indicator Enrichment",
            "pipelines.silver.enrich_indicators",
            [],
        ),
        (
            "Gold Email Verdicts",
            "pipelines.gold.verdicts",
            [],
        ),
        (
            "Verdict Evaluation",
            "pipelines.gold.evaluate_verdicts",
            [],
        ),
        (
            "Campaign Clustering",
            "pipelines.gold.campaigns",
            [],
        ),
        (
            "Campaign Evaluation",
            "pipelines.gold.evaluate_campaigns",
            [],
        ),
    ]


def save_pipeline_report(report):
    """Persist the latest pipeline execution summary."""

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output = REPORT_DIR / "pipeline_run.json"

    output.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    print(
        f"\nPipeline report saved: {output}",
        flush=True,
    )


def run_pipeline(seed=42, through="gold"):
    """Execute the data engineering pipeline."""

    start = perf_counter()

    stages = build_stages(seed)

    # Allow execution up to a selected layer
    stage_limits = {
        "bronze": 1,
        "silver": 5,
        "gold": 9,
    }

    stages = stages[: stage_limits[through]]

    report = {
        "started_at": datetime.now(UTC).isoformat(),
        "seed": seed,
        "target_layer": through,
        "status": "RUNNING",
        "stages": [],
    }

    print("\nPHISHGUARD DATA ENGINEERING PIPELINE")
    print(f"Random seed: {seed}")
    print(f"Target layer: {through.upper()}")
    print(f"Total stages: {len(stages)}")

    for name, module, arguments in stages:
        result = execute_stage(
            name,
            module,
            arguments,
        )

        report["stages"].append(result)

        if result["status"] == "FAIL":
            report["status"] = "FAIL"

            report["failed_stage"] = name

            print(
                f"\nPipeline stopped at: {name}",
                flush=True,
            )

            break

    else:
        report["status"] = "PASS"

    report["finished_at"] = datetime.now(UTC).isoformat()

    report["duration_seconds"] = round(
        perf_counter() - start,
        2,
    )

    report["completed_stages"] = sum(
        stage["status"] == "PASS" for stage in report["stages"]
    )

    print("\n" + "=" * 60)
    print("PIPELINE EXECUTION SUMMARY")
    print("=" * 60)

    for stage in report["stages"]:
        print(f"{stage['stage']}: {stage['status']} ({stage['duration_seconds']}s)")

    print(f"\nCompleted stages: {report['completed_stages']}/{len(stages)}")

    print(f"Overall status: {report['status']}")

    print(f"Total execution time: {report['duration_seconds']} seconds")

    save_pipeline_report(report)

    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PhishGuard Data Engineering Pipeline")

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible generation",
    )

    parser.add_argument(
        "--through",
        choices=["bronze", "silver", "gold"],
        default="gold",
        help="Final pipeline layer to execute",
    )

    args = parser.parse_args()

    result = run_pipeline(
        seed=args.seed,
        through=args.through,
    )

    raise SystemExit(0 if result["status"] == "PASS" else 1)
