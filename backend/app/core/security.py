"""Password hashing and JWT security utilities."""

from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from backend.app.core.config import get_settings

ALGORITHM = "HS256"
TOKEN_ISSUER = "phishguard"
TOKEN_AUDIENCE = "phishguard-api"

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Generate an Argon2 password hash."""

    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """Verify a password against its stored hash."""

    return password_hasher.verify(
        plain_password,
        hashed_password,
    )


def create_access_token(user_id: int) -> str:
    """Create a signed JWT access token."""

    settings = get_settings()

    now = datetime.now(UTC)

    expires_at = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expires_at,
        "iss": TOKEN_ISSUER,
        "aud": TOKEN_AUDIENCE,
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=ALGORITHM,
    )


def decode_access_token(token: str) -> int:
    """Validate a JWT and return the user identifier."""

    settings = get_settings()

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[ALGORITHM],
        issuer=TOKEN_ISSUER,
        audience=TOKEN_AUDIENCE,
        options={
            "require": [
                "sub",
                "exp",
                "iat",
                "iss",
                "aud",
                "type",
            ]
        },
    )

    if payload["type"] != "access":
        raise jwt.InvalidTokenError("Invalid token type.")

    subject = payload["sub"]

    if (
        not isinstance(subject, str)
        or not subject.isascii()
        or not subject.isdigit()
        or len(subject) > 10
    ):
        raise jwt.InvalidTokenError("Invalid token subject.")

    user_id = int(subject)

    if not 1 <= user_id <= 2147483647:
        raise jwt.InvalidTokenError("Invalid user identifier.")

    return user_id
