"""Integration tests for API endpoints."""
import pytest
from fastapi.testclient import TestClient

from src.api.main import create_app


@pytest.fixture
def client():
    """Create test client."""
    app = create_app()
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data
    assert "status" in data


def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_get_styles(client):
    """Test get styles endpoint."""
    response = client.get("/api/v1/styles")
    assert response.status_code == 200
    data = response.json()
    assert "styles" in data
    assert len(data["styles"]) > 0


def test_get_templates(client):
    """Test get templates endpoint."""
    response = client.get("/api/v1/templates/marketing")
    assert response.status_code == 200
    data = response.json()
    assert "scene" in data
    assert "templates" in data
    assert data["scene"] == "marketing"


def test_get_templates_invalid_scene(client):
    """Test get templates with invalid scene."""
    response = client.get("/api/v1/templates/invalid")
    assert response.status_code == 404


def test_write_endpoint_validation(client):
    """Test write endpoint validation."""
    # Test with invalid scene
    response = client.post("/api/v1/write", json={
        "scene": "invalid",
        "template": "test",
        "context": {}
    })
    assert response.status_code == 422

    # Test with missing required fields
    response = client.post("/api/v1/write", json={
        "context": {}
    })
    assert response.status_code == 422
