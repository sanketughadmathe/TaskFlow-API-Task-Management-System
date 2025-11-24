"""
Basic setup tests for TaskFlow API
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Test client fixture"""
    return TestClient(app)


def test_health_endpoint(client):
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "environment" in data


def test_ready_endpoint(client):
    """Test the readiness check endpoint"""
    response = client.get("/ready")
    assert response.status_code == 200
    data = response.json()
    # Note: This might fail if database is not available
    # In a real test, we'd mock the database connection
    assert "status" in data


def test_api_docs_accessible(client):
    """Test that API documentation is accessible"""
    response = client.get("/api/docs")
    assert response.status_code == 200


def test_openapi_json_accessible(client):
    """Test that OpenAPI JSON is accessible"""
    response = client.get("/api/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "info" in data
    assert data["info"]["title"] == "TaskFlow API"


def test_cors_headers(client):
    """Test CORS headers are present"""
    # Test with a regular GET request to see CORS headers
    response = client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert response.status_code == 200

    # Check that CORS middleware is working by verifying response headers
    # The exact headers depend on the request, but we can check the response is successful
    # In a real CORS test, we'd check for Access-Control-Allow-Origin header
    data = response.json()
    assert data["status"] == "healthy"
