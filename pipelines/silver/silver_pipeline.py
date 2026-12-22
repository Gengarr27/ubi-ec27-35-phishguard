import json
from pathlib import Path

import pandas as pd

from pipelines.silver.email_parser import parse_email

# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]

BRONZE_DIR = BASE_DIR / "data" / "bronze"
SILVER_DIR = BASE_DIR / "data" / "silver"


def load_bronze_data():
    """Load raw synthetic email reports."""

    input_file = BRONZE_DIR / "reported_emails.json"

    if not input_file.exists():
        raise FileNotFoundError(
            "Bronze dataset missing. Run the email generator first."
        )

    with input_file.open("r", encoding="utf-8") as file:
        emails = json.load(file)

    if not isinstance(emails, list) or not emails:
        raise ValueError("Bronze dataset must be a non-empty list.")

    return emails


def transform_emails(emails):
    """Parse email records and remove duplicate message IDs."""

    parsed_records = []

    for email in emails:
        if not email.get("message_id"):
            raise ValueError("Email is missing a message ID.")

        parsed_email = parse_email(email)

        parsed_records.append(parsed_email)

    dataframe = pd.DataFrame(parsed_records)

    dataframe = dataframe.drop_duplicates(
        subset=["message_id"],
        keep="first",
    )

    return dataframe.reset_index(drop=True)


def extract_indicators(dataframe):
    """Convert extracted indicators into individual records."""

    indicators = []

    for email in dataframe.to_dict(orient="records"):
        message_id = email["message_id"]

        # Extract sender and reply-to domains
        for field in ["sender_domain", "reply_to_domain"]:
            domain = email.get(field)

            if domain:
                indicators.append(
                    {
                        "message_id": message_id,
                        "indicator_type": "domain",
                        "indicator_value": domain,
                        "source": field,
                    }
                )

        # Extract URLs
        for url in email["urls"]:
            indicators.append(
                {
                    "message_id": message_id,
                    "indicator_type": "url",
                    "indicator_value": url,
                    "source": "email_url",
                }
            )

        # Extract URL domains
        for domain in email["url_domains"]:
            indicators.append(
                {
                    "message_id": message_id,
                    "indicator_type": "domain",
                    "indicator_value": domain,
                    "source": "url_domain",
                }
            )

        # Extract attachment hashes
        for hash_value in email["attachment_hashes"]:
            indicators.append(
                {
                    "message_id": message_id,
                    "indicator_type": "sha256",
                    "indicator_value": hash_value,
                    "source": "attachment",
                }
            )

        # Extract received header hosts
        for host in email["received_hosts"]:
            indicators.append(
                {
                    "message_id": message_id,
                    "indicator_type": "domain",
                    "indicator_value": host,
                    "source": "received_header",
                }
            )

    indicator_df = pd.DataFrame(
        indicators,
        columns=[
            "message_id",
            "indicator_type",
            "indicator_value",
            "source",
        ],
    )

    indicator_df = indicator_df.drop_duplicates()

    return indicator_df.reset_index(drop=True)


def save_silver_data(email_df, indicator_df):
    """Save processed datasets to the Silver layer."""

    SILVER_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    email_file = SILVER_DIR / "parsed_emails.json"

    indicator_file = SILVER_DIR / "indicators.json"

    email_df.to_json(
        email_file,
        orient="records",
        indent=4,
        force_ascii=False,
    )

    indicator_df.to_json(
        indicator_file,
        orient="records",
        indent=4,
        force_ascii=False,
    )


def run_silver_pipeline():
    """Execute the Bronze to Silver transformation."""

    print("Starting Silver pipeline...")

    emails = load_bronze_data()

    print(f"Bronze records loaded: {len(emails)}")

    email_df = transform_emails(emails)

    print(f"Parsed emails: {len(email_df)}")

    duplicates = len(emails) - len(email_df)

    print(f"Duplicates removed: {duplicates}")

    indicator_df = extract_indicators(email_df)

    print(f"Total indicator records: {len(indicator_df)}")

    print("\nIndicator distribution:")

    print(indicator_df["indicator_type"].value_counts())

    print("\nEmail statistics:")

    print(f"Emails containing URLs: {email_df['has_url'].sum()}")

    print(f"Emails containing attachments: {email_df['has_attachment'].sum()}")

    print(f"Domain mismatches: {email_df['domain_mismatch'].sum()}")

    save_silver_data(email_df, indicator_df)

    print("\nSilver pipeline completed successfully.")

    return email_df, indicator_df


if __name__ == "__main__":
    run_silver_pipeline()
