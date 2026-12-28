"""Authentication response schemas."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class TokenResponse(BaseModel):
    """Successful authentication response."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    """Public user information."""

    id: int
    username: str
    email: str
    full_name: str
    role: Literal["analyst", "soc_lead"]
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True,
    )


class AuthError(BaseModel):
    """Authentication error response."""

    detail: str
    status_code: int
    request_id: str
