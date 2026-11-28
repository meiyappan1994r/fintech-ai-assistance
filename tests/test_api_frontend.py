from fastapi.testclient import TestClient

from src.api.main import app


def test_root_serves_assistant_frontend():
    response = TestClient(app).get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Fintech AI Assistance" in response.text
    assert 'id="askForm"' in response.text
