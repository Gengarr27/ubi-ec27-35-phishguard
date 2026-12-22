"""Validate synthetic Bronze reports and Silver indicators without network access."""

import argparse
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

DATA = Path(__file__).resolve().parents[2] / "data"

TEXT_FIELDS = (
    "from",
    "reply_to",
    "subject",
    "body",
    "reported_by",
    "reported_at",
)

LABEL = re.compile(
    r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",
    re.IGNORECASE,
)

URL = re.compile(
    r"""https?://[^\s<>"']+""",
    re.IGNORECASE,
)

HOST = re.compile(r"(?<![\w.-])(?:[\w-]+\.)+[a-zA-Z]{2,}(?![\w-])")

RESERVED = (
    "example.com",
    "example.org",
    "example.net",
    "test",
    "example",
    "invalid",
    "localhost",
)


def present(value):
    """Check whether a non-empty string is present."""

    return isinstance(value, str) and bool(value.strip())


def valid_host(host):
    """Validate hostname structure."""

    return bool(
        host
        and "." in host
        and len(host) <= 253
        and all(LABEL.fullmatch(p) for p in host.split("."))
    )


def reserved(host):
    """Check whether a domain is reserved for testing."""

    host = host.lower().rstrip(".")

    return valid_host(host) and any(
        host == s or host.endswith("." + s) for s in RESERVED
    )


def url_host(value):
    """Extract a valid hostname from a URL."""

    if not present(value) or any(c.isspace() for c in value):
        return None

    try:
        u = urlsplit(value)

        if u.scheme not in ("https", "http") or u.username is not None or u.port == 0:
            return None

        return u.hostname if valid_host(u.hostname) else None

    except ValueError:
        return None


def valid_time(value):
    """Check whether a timestamp contains timezone information."""

    try:
        return datetime.fromisoformat(value).utcoffset() is not None

    except (TypeError, ValueError):
        return False


def items(row, key):
    """Safely retrieve list-based fields."""

    value = row.get(key)

    return value if isinstance(value, list) else []


def complete(row):
    """Validate mandatory email fields."""

    headers = items(row, "received_headers")

    return (
        all(present(row.get(k)) for k in TEXT_FIELDS)
        and all(isinstance(row.get(k), list) for k in ("attachments", "urls"))
        and bool(headers)
        and all(map(present, headers))
    )


def urls(row):
    """Extract URLs from structured fields and email body."""

    return list(items(row, "urls")) + URL.findall(str(row.get("body", "")))


def safe_report(row):
    """Validate reserved domains in Bronze email reports."""

    for field in (
        "from",
        "reply_to",
        "to",
        "reported_by",
    ):
        if field == "to" and field not in row:
            continue

        address = str(row.get(field, "")).strip().rstrip(">")

        if "@" not in address or not reserved(address.rsplit("@", 1)[1]):
            return False

    for link in urls(row):
        if not reserved(url_host(link) or ""):
            return False

    for value in [
        row.get("body"),
        row.get("subject"),
        row.get("message_id"),
        *items(row, "received_headers"),
    ]:
        if any(not reserved(host) for host in HOST.findall(str(value))):
            return False

    return True


def safe_indicator(row):
    """Validate Silver indicator domains and URLs."""

    kind = row.get("indicator_type")
    value = row.get("indicator_value")

    if kind == "domain":
        return present(value) and reserved(value)

    if kind == "url":
        return reserved(url_host(value) or "")

    return kind == "sha256"


def key(row):
    """Extract and normalise a message ID."""

    value = row.get("message_id")

    return value.strip() if present(value) else ""


def evaluate(bronze, silver, indicators):
    """Execute all eight data quality checks."""

    results = []

    def check(code, name, source, rows, ok):

        failures = [n for n, row in enumerate(rows, 1) if not ok(row)]

        results.append(
            {
                "check_id": code,
                "name": name,
                "source": source,
                "checked": len(rows),
                "failed": len(failures),
                "sample_rows": failures[:5],
                "status": ("FAIL" if failures else "PASS"),
            }
        )

    seen = set()

    def unique(row):

        identifier = key(row)

        if identifier in seen:
            return False

        if identifier:
            seen.add(identifier)

        return True

    # DQ01 - Missing message IDs
    check(
        "DQ01",
        "Message ID present",
        "bronze",
        bronze,
        key,
    )

    # DQ02 - Duplicate message IDs
    check(
        "DQ02",
        "Unique message ID",
        "bronze",
        bronze,
        unique,
    )

    # DQ03 - URL validation
    check(
        "DQ03",
        "Valid HTTP(S) URLs",
        "bronze",
        bronze,
        lambda r: all(url_host(u) for u in urls(r)),
    )

    # DQ04 - Attachment hash validation
    check(
        "DQ04",
        "Valid SHA-256 format",
        "bronze",
        bronze,
        lambda r: all(
            isinstance(a, dict)
            and re.fullmatch(
                "[a-fA-F0-9]{64}",
                str(a.get("sha256", "")),
            )
            for a in items(r, "attachments")
        ),
    )

    # DQ05 - Mandatory field validation
    check(
        "DQ05",
        "Required fields",
        "bronze",
        bronze,
        complete,
    )

    # DQ06 - Timestamp validation
    check(
        "DQ06",
        "Timezone-aware report time",
        "bronze",
        bronze,
        lambda r: valid_time(r.get("reported_at")),
    )

    # DQ07 - Reserved domain validation
    combined = bronze + indicators

    check(
        "DQ07",
        "Reserved domains",
        "bronze then indicators",
        combined,
        lambda r: safe_indicator(r) if "indicator_type" in r else safe_report(r),
    )

    # DQ08 - Referential integrity
    ids = {key(r) for r in silver if key(r)}

    check(
        "DQ08",
        "Indicator has a parent email",
        "indicators",
        indicators,
        lambda r: key(r) in ids,
    )

    return results


def load(path):
    """Load and validate a JSON dataset."""

    rows = json.loads(path.read_text(encoding="utf-8"))

    if (
        not isinstance(rows, list)
        or not rows
        or not all(isinstance(r, dict) for r in rows)
    ):
        raise ValueError(f"{path} must contain a non-empty list of JSON objects")

    return rows


def run(data):
    """Run quality checks and persist the results."""

    output = data / "quality" / "results.json"

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report = {
        "checked_at": datetime.now(UTC).isoformat(),
        "status": "ERROR",
        "checks": [],
    }

    try:
        report["checks"] = evaluate(
            load(data / "bronze/reported_emails.json"),
            load(data / "silver/parsed_emails.json"),
            load(data / "silver/indicators.json"),
        )

        report["status"] = (
            "PASS" if all(c["status"] == "PASS" for c in report["checks"]) else "FAIL"
        )

    except (OSError, ValueError) as exc:
        report["error"] = str(exc)

        print("Input error:", exc)

    # Save quality report
    temp = output.with_suffix(".tmp")

    temp.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    temp.replace(output)

    # Display individual quality check results
    for c in report["checks"]:
        print(
            c["check_id"],
            c["status"],
            c["name"],
            f"({c['failed']} failed / {c['checked']} checked)",
        )

    print(
        "Overall:",
        report["status"],
        " | Report:",
        output,
    )

    return {
        "PASS": 0,
        "FAIL": 1,
        "ERROR": 2,
    }[report["status"]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DATA,
    )

    raise SystemExit(run(parser.parse_args().data_dir))
