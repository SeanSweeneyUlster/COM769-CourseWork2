from fastapi.testclient import TestClient

from backend.app.main import app


def test_health_endpoint_returns_healthy_status():
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
