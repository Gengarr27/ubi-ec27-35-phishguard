import argparse
import json
import random
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit

# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]

SILVER_DIR = BASE_DIR / "data" / "silver"

REFERENCE_DIR = BASE_DIR / "data" / "reference"


# Fixed reference date for reproducibility
REFERENCE_DATE = date(2026, 12, 1)


# Fictional intelligence feed
KNOWN_THREATS = {
    "portal1.test",
    "portal2.test",
    "portal4.test",
    "portal5.test",
    "portal7.test",
    "portal8.test",
    "portal10.test",
    "portal11.test",
    "portal13.test",
    "portal15.test",
    "portal16.test",
    "portal18.test",
    "portal20.test",
    "portal21.test",
    "portal23.test",
    "portal24.test",
}


def load_indicators():
    """Load extracted Silver indicators."""

    file_path = SILVER_DIR / "indicators.json"

    if not file_path.exists():
        raise FileNotFoundError(
            "Silver indicators missing. Run the Silver pipeline first."
        )

    with file_path.open("r", encoding="utf-8") as file:
        indicators = json.load(file)

    if not isinstance(indicators, list) or not indicators:
        raise ValueError("Indicator dataset must be a non-empty list.")

    return indicators


def extract_unique_domains(indicators):
    """Extract unique domains from Silver data."""

    domains = set()

    for record in indicators:
        if record["indicator_type"] == "domain":
            domain = record["indicator_value"].lower()

            if not domain.endswith((".test", ".example")):
                raise ValueError("Unexpected non-reserved domain.")

            domains.add(domain)

    return sorted(domains)


def generate_domain_age(domains, seed=42):
    """Generate reproducible synthetic domain ages."""

    rng = random.Random(seed)

    domain_records = []

    for domain in sorted(domains):
        if domain in KNOWN_THREATS:
            # Some known threats also use older domains
            if rng.random() < 0.75:
                age_days = rng.randint(1, 30)
            else:
                age_days = rng.randint(91, 1000)

        elif domain == "office.example":
            age_days = 1825

        else:
            # Recently registered domains can also be legitimate
            if rng.random() < 0.20:
                age_days = rng.randint(1, 30)
            else:
                age_days = rng.randint(31, 2000)

        registration_date = REFERENCE_DATE - timedelta(days=age_days)

        domain_records.append(
            {
                "domain": domain,
                "registration_date": (registration_date.isoformat()),
                "reference_date": (REFERENCE_DATE.isoformat()),
                "domain_age_days": age_days,
                "is_new_domain": age_days <= 30,
                "source": "synthetic_domain_registry",
            }
        )

    return domain_records


def generate_threat_intel(indicators, seed=42):
    """Create a synthetic threat intelligence blocklist."""

    rng = random.Random(seed)

    threat_records = []

    domains = extract_unique_domains(indicators)

    # Domain blocklist
    for domain in domains:
        if domain in KNOWN_THREATS:
            threat_records.append(
                {
                    "indicator_type": "domain",
                    "indicator_value": domain,
                    "is_blocklisted": True,
                    "threat_category": "phishing",
                    "severity": rng.choice(["high", "critical"]),
                    "reputation_score": rng.randint(0, 25),
                    "source": "synthetic_threat_feed",
                }
            )

    # Identify reports containing known threat domains
    threat_message_ids = {
        record["message_id"]
        for record in indicators
        if record["indicator_type"] == "domain"
        and record["indicator_value"] in KNOWN_THREATS
    }

    suspicious_urls = set()
    suspicious_hashes = set()

    for record in indicators:
        indicator_type = record["indicator_type"]
        value = record["indicator_value"]

        if indicator_type == "url":
            hostname = urlsplit(value).hostname

            if not hostname or not hostname.endswith((".test", ".example")):
                raise ValueError("Unexpected non-reserved URL.")

            if hostname in KNOWN_THREATS:
                suspicious_urls.add(value)

        elif indicator_type == "sha256" and record["message_id"] in threat_message_ids:
            suspicious_hashes.add(value)

    # Simulate partial URL intelligence coverage
    for url in sorted(suspicious_urls):
        if rng.random() < 0.25:
            threat_records.append(
                {
                    "indicator_type": "url",
                    "indicator_value": url,
                    "is_blocklisted": True,
                    "threat_category": "phishing",
                    "severity": "high",
                    "reputation_score": rng.randint(0, 20),
                    "source": "synthetic_threat_feed",
                }
            )

    # Simulate known suspicious attachment hashes
    for hash_value in sorted(suspicious_hashes):
        if rng.random() < 0.70:
            threat_records.append(
                {
                    "indicator_type": "sha256",
                    "indicator_value": hash_value,
                    "is_blocklisted": True,
                    "threat_category": ("suspicious_attachment"),
                    "severity": "critical",
                    "reputation_score": rng.randint(0, 10),
                    "source": "synthetic_threat_feed",
                }
            )

    return threat_records


def save_reference_data(domain_records, threat_records):
    """Save synthetic threat intelligence datasets."""

    REFERENCE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    domain_file = REFERENCE_DIR / "domain_age.json"

    threat_file = REFERENCE_DIR / "threat_intel.json"

    domain_file.write_text(
        json.dumps(domain_records, indent=4),
        encoding="utf-8",
    )

    threat_file.write_text(
        json.dumps(threat_records, indent=4),
        encoding="utf-8",
    )


def run_threat_intel_generator(seed=42):
    """Execute the threat intelligence generator."""

    print("Starting threat intelligence generation...")

    indicators = load_indicators()

    domains = extract_unique_domains(indicators)

    domain_records = generate_domain_age(
        domains,
        seed,
    )

    threat_records = generate_threat_intel(
        indicators,
        seed,
    )

    save_reference_data(
        domain_records,
        threat_records,
    )

    print(f"Indicators loaded: {len(indicators)}")

    print(f"Unique domains: {len(domains)}")

    print(f"Domain age records: {len(domain_records)}")

    print(f"Total blocklist records: {len(threat_records)}")

    print("\nBlocklist distribution:")

    for indicator_type in [
        "domain",
        "url",
        "sha256",
    ]:
        count = sum(
            record["indicator_type"] == indicator_type for record in threat_records
        )

        print(f"{indicator_type}: {count}")

    new_domains = sum(record["is_new_domain"] for record in domain_records)

    print(f"\nRecently registered domains: {new_domains}")

    print("\nThreat intelligence generation completed successfully.")

    return domain_records, threat_records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate synthetic threat intelligence"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
    )

    args = parser.parse_args()

    run_threat_intel_generator(args.seed)
