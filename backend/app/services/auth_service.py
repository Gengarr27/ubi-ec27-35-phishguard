"""Authentication business logic."""

import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.security import (
    hash_password,
    verify_password,
)
from backend.app.models.user import User

DUMMY_HASH = hash_password(secrets.token_hex(32))


def get_user_by_username(
    db: Session,
    username: str,
) -> User | None:
    """Retrieve a user by username."""

    return db.scalar(select(User).where(User.username == username.strip().lower()))


def authenticate_user(
    db: Session,
    username: str,
    password: str,
) -> User | None:
    """Authenticate an active application user."""

    user = get_user_by_username(
        db,
        username,
    )

    if user is None:
        verify_password(password, DUMMY_HASH)
        return None

    if not verify_password(
        password,
        user.password_hash,
    ):
        return None

    if not user.is_active:
        return None

    return user
