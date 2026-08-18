from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_unified_success_response():
    response = TestClient(app).get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "code": 0,
        "message": "ok",
        "data": {"status": "ok"},
    }
