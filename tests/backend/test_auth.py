"""Automated authentication and RBAC tests."""

import secrets
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from backend.app.core.config import get_settings
from backend.app.core.security import (
    ALGORITHM,
    TOKEN_AUDIENCE,
    TOKEN_ISSUER,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from backend.app.database.session import get_db
from backend.app.main import app
from backend.app.models.user import User


@pytest.fixture(autouse=True)
def temporary_jwt_secret(monkeypatch):
    """Use an isolated JWT signing key."""

    settings = get_settings()

    monkeypatch.setattr(
        settings,
        "JWT_SECRET",
        SecretStr(secrets.token_hex(32)),
    )


@pytest.fixture(scope="module")
def test_password():
    return secrets.token_urlsafe(24)


@pytest.fixture(scope="module")
def password_hash(test_password):
    return hash_password(test_password)


@pytest.fixture
def db(password_hash):
    """Create an isolated database for authentication tests."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    User.__table__.create(engine)

    with Session(engine) as session:
        session.add_all(
            [
                User(
                    username="analyst",
                    email="analyst@phishguard.example",
                    full_name="SOC Analyst",
                    password_hash=password_hash,
                    role="analyst",
                    is_active=True,
                ),
                User(
                    username="soclead",
                    email="soclead@phishguard.example",
                    full_name="SOC Lead",
                    password_hash=password_hash,
                    role="soc_lead",
                    is_active=True,
                ),
                User(
                    username="inactive",
                    email="inactive@phishguard.example",
                    full_name="Inactive User",
                    password_hash=password_hash,
                    role="analyst",
                    is_active=False,
                ),
            ]
        )

        session.commit()

        yield session

    engine.dispose()


@pytest.fixture
def client(db):
    """Override the application database dependency."""

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)


def login_user(client, username, password):
    """Submit login credentials."""

    return client.post(
        "/auth/login",
        data={
            "username": username,
            "password": password,
        },
    )


def auth_headers(client, username, password):
    """Return authenticated request headers."""

    response = login_user(
        client,
        username,
        password,
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_password_hashing(test_password, password_hash):
    assert password_hash != test_password
    assert password_hash.startswith("$argon2")


def test_correct_password(test_password, password_hash):
    assert verify_password(
        test_password,
        password_hash,
    )


def test_incorrect_password(password_hash):
    assert not verify_password(
        "incorrect-password",
        password_hash,
    )


def test_token_generation():
    token = create_access_token(1)

    assert isinstance(token, str)
    assert decode_access_token(token) == 1


def test_invalid_token():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid-token")


def test_expired_token():
    settings = get_settings()

    now = datetime.now(UTC)

    payload = {
        "sub": "1",
        "iat": now - timedelta(hours=2),
        "exp": now - timedelta(hours=1),
        "iss": TOKEN_ISSUER,
        "aud": TOKEN_AUDIENCE,
        "type": "access",
    }

    token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=ALGORITHM,
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


@pytest.mark.parametrize(
    "username",
    ["analyst", "soclead"],
)
def test_successful_login(
    client,
    test_password,
    username,
):
    response = login_user(
        client,
        username,
        test_password,
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0


def test_wrong_password(client):
    response = login_user(
        client,
        "analyst",
        "incorrect-password",
    )

    assert response.status_code == 401


def test_unknown_user(client, test_password):
    response = login_user(
        client,
        "unknown",
        test_password,
    )

    assert response.status_code == 401


def test_inactive_user(client, test_password):
    response = login_user(
        client,
        "inactive",
        test_password,
    )

    assert response.status_code == 401


def test_missing_credentials(client):
    response = client.post("/auth/login")

    assert response.status_code == 422


def test_unauthenticated_profile(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_invalid_bearer_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_authenticated_profile(client, test_password):
    headers = auth_headers(
        client,
        "analyst",
        test_password,
    )

    response = client.get(
        "/auth/me",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["username"] == "analyst"
    assert data["role"] == "analyst"
    assert "password_hash" not in data


def test_analyst_access_denied(client, test_password):
    headers = auth_headers(
        client,
        "analyst",
        test_password,
    )

    response = client.get(
        "/auth/users",
        headers=headers,
    )

    assert response.status_code == 403


def test_soc_lead_access_allowed(client, test_password):
    headers = auth_headers(
        client,
        "soclead",
        test_password,
    )

    response = client.get(
        "/auth/users",
        headers=headers,
    )

    assert response.status_code == 200

    users = response.json()

    assert len(users) == 3

    for user in users:
        assert "password_hash" not in user


def test_unauthenticated_user_list(client):
    response = client.get("/auth/users")

    assert response.status_code == 401


def test_deleted_user_token(client):
    token = create_access_token(9999)

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_inactive_user_token(client):
    token = create_access_token(3)

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
