from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, base_url="http://localhost:8000")


def test_health_reports_unconfigured_jira():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "jira_configured": False}


def test_root_redirects_to_ui():
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/ui/"


def test_github_flow_requires_a_token():
    response = client.post("/tickets/PROJ-1/github-flow", json={"language": "python"})
    assert response.status_code == 503
    assert "GITHUB_TOKEN" in response.json()["detail"]
