"""Verify synthetic indicator domains for AC-06."""

import json
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"

OUTPUT = DATA_DIR / "evaluation" / "domain_validation.json"

RESERVED_SUFFIXES = (
    ".test",
    ".example",
    ".invalid",
    ".localhost",
)

RESERVED_NAMES = {
    "localhost",
    "example.com",
    "example.net",
    "example.org",
}


def is_reserved(host: str) -> bool:
    """Check whether a hostname uses a reserved namespace."""

    host = host.strip().lower().rstrip(".")

    if not host:
        return False

    return (
        host in RESERVED_NAMES
        or host.endswith(RESERVED_SUFFIXES)
        or any(
            host.endswith(f".{name}") for name in RESERVED_NAMES if name != "localhost"
        )
    )


def load_json(relative_path: str) -> list:
    """Load a generated JSON dataset."""

    path = DATA_DIR / relative_path

    return json.loads(path.read_text(encoding="utf-8"))


def scan_datasets() -> dict:
    """Validate generated domains and URLs."""

    indicators = load_json("silver/enriched_indicators.json")

    intelligence = load_json("reference/threat_intel.json")

    ages = load_json("reference/domain_age.json")

    if not indicators or not intelligence or not ages:
        raise ValueError("Required datasets are empty.")

    invalid = []
    unique_hosts = set()

    domain_count = 0
    url_count = 0

    for record in [*indicators, *intelligence]:
        kind = record["indicator_type"]
        value = record["indicator_value"]

        if kind == "domain":
            host = value
            domain_count += 1

        elif kind == "url":
            parsed = urlsplit(value)

            host = parsed.hostname or ""

            if parsed.scheme not in {"http", "https"}:
                invalid.append(value)
                continue

            url_count += 1

        else:
            continue

        unique_hosts.add(host.lower())

        if not is_reserved(host):
            invalid.append(host)

    for record in ages:
        host = record["domain"]

        unique_hosts.add(host.lower())

        if not is_reserved(host):
            invalid.append(host)

    return {
        "domain_records": domain_count,
        "url_records": url_count,
        "domain_age_records": len(ages),
        "unique_hosts": len(unique_hosts),
        "invalid_count": len(invalid),
        "invalid_hosts": sorted(set(invalid)),
        "passed": len(invalid) == 0,
    }


def scan_repository() -> dict:
    """Identify literal URL hosts in tracked text files."""

    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=BASE_DIR,
        capture_output=True,
        check=True,
    )

    files = result.stdout.decode("utf-8").split("\0")

    pattern = re.compile(
        r"https?://([a-zA-Z0-9.-]+)",
        re.IGNORECASE,
    )

    external = {}

    scanned = 0

    for filename in files:
        if not filename:
            continue

        path = BASE_DIR / filename

        if not path.is_file():
            continue

        if path.name == "package-lock.json":
            continue

        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        scanned += 1

        for match in pattern.finditer(content):
            host = match.group(1).lower()

            if is_reserved(host):
                continue

            if host in {
                "127.0.0.1",
                "0.0.0.0",
                "host.docker.internal",
                "backend",
                "frontend",
                "db",
            }:
                continue

            external.setdefault(host, set()).add(filename)

    return {
        "files_scanned": scanned,
        "external_url_hosts_for_review": {
            host: sorted(paths) for host, paths in sorted(external.items())
        },
    }


def main() -> None:
    """Generate reserved-domain verification evidence."""

    datasets = scan_datasets()

    repository = scan_repository()

    report = {
        "evaluated_at": datetime.now(UTC).isoformat(),
        "acceptance_criterion": "AC-06",
        "datasets": datasets,
        "repository": repository,
    }

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("=" * 65)
    print("PHISHGUARD DOMAIN SAFETY VERIFICATION")
    print("=" * 65)

    print("Domain records:", datasets["domain_records"])
    print("URL records:", datasets["url_records"])
    print("Unique hosts:", datasets["unique_hosts"])
    print("Invalid hosts:", datasets["invalid_count"])

    print(
        "Synthetic indicator validation:",
        "PASS" if datasets["passed"] else "FAIL",
    )

    print(
        "Repository files scanned:",
        repository["files_scanned"],
    )

    print("\nExternal URL hosts requiring classification")

    for host, files in repository["external_url_hosts_for_review"].items():
        print(f"{host} | {', '.join(files)}")

    print("\nSaved:", OUTPUT)

    if not datasets["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
