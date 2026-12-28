"""Authentication and role-based access dependencies."""

from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from backend.app.core.security import decode_access_token
from backend.app.database.session import get_db
from backend.app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="auth/login",
)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Retrieve the current authenticated user."""

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        user_id = decode_access_token(token)

    except jwt.InvalidTokenError as exc:
        raise credentials_exception from exc

    user = db.get(User, user_id)

    if user is None or not user.is_active:
        raise credentials_exception

    return user


def require_soc_lead(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
) -> User:
    """Restrict access to SOC leads."""

    if current_user.role != "soc_lead":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="SOC lead permission required.",
        )

    return current_user
