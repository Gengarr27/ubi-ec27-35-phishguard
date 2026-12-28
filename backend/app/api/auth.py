"""Authentication and user access endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.dependencies import (
    get_current_user,
    require_soc_lead,
)
from backend.app.core.security import create_access_token
from backend.app.database.session import get_db
from backend.app.models.user import User
from backend.app.schemas.auth import (
    AuthError,
    TokenResponse,
    UserResponse,
)
from backend.app.services.auth_service import authenticate_user

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate a user and generate a JWT",
    responses={
        401: {"model": AuthError},
    },
)
def login(
    form_data: Annotated[
        OAuth2PasswordRequestForm,
        Depends(),
    ],
    db: Annotated[Session, Depends(get_db)],
):
    """Validate login credentials and issue an access token."""

    user = authenticate_user(
        db,
        form_data.username,
        form_data.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(user.id)

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=(get_settings().ACCESS_TOKEN_EXPIRE_MINUTES * 60),
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Retrieve the current authenticated user",
    responses={
        401: {"model": AuthError},
    },
)
def get_profile(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
):
    """Return the authenticated user's profile."""

    return current_user


@router.get(
    "/users",
    response_model=list[UserResponse],
    summary="List application users for SOC leads",
    responses={
        401: {"model": AuthError},
        403: {"model": AuthError},
    },
)
def list_users(
    db: Annotated[Session, Depends(get_db)],
    _current_user: Annotated[
        User,
        Depends(require_soc_lead),
    ],
):
    """Allow SOC leads to view application users."""

    return db.scalars(select(User).order_by(User.id)).all()
