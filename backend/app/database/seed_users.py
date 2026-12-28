"""Create local demonstration accounts for PhishGuard."""

from getpass import getpass

from sqlalchemy import select

from backend.app.core.security import hash_password
from backend.app.database.session import get_session_factory
from backend.app.models.user import User

DEMO_USERS = [
    {
        "username": "analyst",
        "email": "analyst@phishguard.example",
        "full_name": "SOC Analyst",
        "role": "analyst",
    },
    {
        "username": "soclead",
        "email": "soclead@phishguard.example",
        "full_name": "SOC Lead",
        "role": "soc_lead",
    },
]


def read_password(username: str) -> str:
    """Read a password without displaying it."""

    while True:
        password = getpass(f"Enter password for {username}: ")

        if len(password) < 12:
            print("Use at least 12 characters.")
            continue

        confirmation = getpass("Confirm password: ")

        if password != confirmation:
            print("Passwords do not match.")
            continue

        return password


def seed_users() -> None:
    """Create missing demonstration accounts."""

    session_factory = get_session_factory()

    with session_factory.begin() as db:
        for account in DEMO_USERS:
            username = account["username"]

            existing = db.scalar(select(User).where(User.username == username))

            if existing is not None:
                print(f"Account already exists: {username}")
                continue

            password = read_password(username)

            user = User(
                **account,
                password_hash=hash_password(password),
                is_active=True,
            )

            db.add(user)

            print(f"Prepared account: {username}")

    print("User creation completed successfully.")


if __name__ == "__main__":
    seed_users()
