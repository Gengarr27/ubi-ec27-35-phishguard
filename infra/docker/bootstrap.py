"""Initialize the PhishGuard Docker deployment."""

import os
import subprocess
import sys

from sqlalchemy import func, select

from backend.app.core.security import hash_password
from backend.app.database.seed_users import DEMO_USERS
from backend.app.database.session import get_session_factory
from backend.app.models import (
    Action,
    AuditLog,
    Campaign,
    Indicator,
    ReportedEmail,
    User,
    Verdict,
)


def run_module(module: str, *arguments: str) -> None:
    """Run a Python module and stop on failure."""

    print(f"Running {module}...", flush=True)

    subprocess.run(
        [sys.executable, "-m", module, *arguments],
        check=True,
    )


def create_demo_users() -> None:
    """Create missing demonstration users."""

    factory = get_session_factory()

    with factory.begin() as db:
        for account in DEMO_USERS:
            username = account["username"]

            existing = db.scalar(
                select(User).where(
                    User.username == username,
                )
            )

            if existing is not None:
                print(f"Existing account preserved: {username}")
                continue

            variable = f"DEMO_{username.upper()}_PASSWORD"

            password = os.getenv(variable, "")

            if len(password) < 12:
                raise ValueError(f"{variable} must contain at least 12 characters.")

            db.add(
                User(
                    **account,
                    password_hash=hash_password(password),
                    is_active=True,
                )
            )

            print(f"Created account: {username}")


def initialize_datasets() -> None:
    """Load synthetic datasets only into an empty database."""

    factory = get_session_factory()

    with factory() as db:
        reports = db.scalar(select(func.count(ReportedEmail.id))) or 0

        indicators = db.scalar(select(func.count(Indicator.id))) or 0

        verdicts = db.scalar(select(func.count(Verdict.id))) or 0

        campaigns = db.scalar(select(func.count(Campaign.id))) or 0

        actions = db.scalar(select(func.count(Action.id))) or 0

        audits = db.scalar(select(func.count(AuditLog.id))) or 0

    print(f"Existing reports: {reports}")
    print(f"Existing indicators: {indicators}")
    print(f"Existing verdicts: {verdicts}")
    print(f"Existing campaigns: {campaigns}")
    print(f"Existing actions: {actions}")
    print(f"Existing audit records: {audits}")

    if reports > 0:
        if not indicators or not verdicts or not campaigns:
            raise RuntimeError(
                "Incomplete database detected. Automatic reload has been prevented."
            )

        print("Existing datasets preserved.")
        return

    if any([indicators, verdicts, campaigns, actions, audits]):
        raise RuntimeError(
            "Existing application records detected. "
            "Automatic reload has been prevented."
        )

    print("Empty database detected.")

    run_module(
        "pipelines.run_pipeline",
        "--seed",
        os.getenv("RANDOM_SEED", "42"),
        "--through",
        "gold",
    )

    run_module("pipelines.loaders.load_pipeline")

    with factory() as db:
        total = db.scalar(select(func.count(ReportedEmail.id)))

        expected = int(os.getenv("SYNTHETIC_EMAIL_COUNT", "3000"))

        if total != expected:
            raise RuntimeError(f"Expected {expected} reports, received {total}.")

    print("Synthetic datasets initialized successfully.")


def main() -> None:
    """Initialize the complete application."""

    print("=" * 60)
    print("PHISHGUARD DATABASE INITIALIZATION")
    print("=" * 60)

    print("1/4 Applying database migrations...")

    run_module("alembic", "upgrade", "head")

    print("2/4 Initializing synthetic datasets...")

    initialize_datasets()

    print("3/4 Creating demonstration accounts...")

    create_demo_users()

    print("4/4 Indexing knowledge documents...")

    run_module("ai.rag.index_documents")

    print("=" * 60)
    print("PHISHGUARD INITIALIZATION COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
