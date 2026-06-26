from fastapi.testclient import TestClient

from api.main import app


def test_healthz() -> None:
    client = TestClient(app)
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_missing_repo_config_returns_400() -> None:
    client = TestClient(app)
    response = client.get("/api/pulls")
    assert response.status_code == 400
    assert "owner and repo" in response.json()["detail"]
