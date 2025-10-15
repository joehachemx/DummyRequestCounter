from fastapi.testclient import TestClient
from app.app import app, redis
import pytest

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_redis():
    """Ensure Redis is clean before each test."""
    redis.flushall()
    yield
    redis.flushall()

def test_health_endpoint_connected():
    """Test that the health endpoint returns healthy status when Redis is up."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["redis"] == "connected"

def test_hello_endpoint_increments_hits():
    """Test that hitting '/' increments Redis hit counter."""
    # First request
    response1 = client.get("/")
    assert response1.status_code == 200
    assert "Hello! This page has been visited 1 times." in response1.text

    # Second request
    response2 = client.get("/")
    assert response2.status_code == 200
    assert "Hello! This page has been visited 2 times." in response2.text

def test_redis_disconnected(monkeypatch):
    """Test health endpoint behavior when Redis is disconnected."""
    def mock_ping():
        raise ConnectionError("Redis down")
    monkeypatch.setattr(redis, "ping", mock_ping)

    response = client.get("/health")
    data = response.json()
    assert data["status"] == "unhealthy"
    assert data["redis"] == "disconnected"
    assert "error" in data