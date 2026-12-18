from fastapi.testclient import TestClient

from backend.app.core.config import get_settings
from backend.app.main import app

client = TestClient(app)
settings = get_settings()


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to PhishGuard"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_health_response_structure():
    response = client.get("/health")

    data = response.json()

    assert "status" in data
    assert "service" in data
    assert "version" in data
    assert "environment" in data


def test_application_configuration():
    response = client.get("/health")

    data = response.json()

    assert data["service"] == settings.APP_NAME
    assert data["version"] == settings.APP_VERSION
    assert data["environment"] == settings.APP_ENV


def test_swagger_documentation():
    response = client.get("/docs")

    assert response.status_code == 200


def test_openapi_schema():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/health" in response.json()["paths"]


def test_invalid_endpoint():
    response = client.get("/invalid-endpoint")

    assert response.status_code == 404
