import dotenv
import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app

client = TestClient(app, base_url="http://localhost:8000")


@pytest.fixture
def saved_tokens(monkeypatch):
    monkeypatch.setattr(settings, "jira_url", "https://example.atlassian.net")
    monkeypatch.setattr(settings, "jira_username", "me@example.com")
    monkeypatch.setattr(settings, "jira_api_token", "jira-secret")
    monkeypatch.setattr(settings, "github_token", "github-secret")


@pytest.fixture
def jira_calls(monkeypatch):
    """Record Jira and .env writes instead of performing them."""
    calls = []

    def get(self, url, **kwargs):
        calls.append(("jira", url, kwargs["auth"]))
        return httpx.Response(200)

    monkeypatch.setattr(httpx.Client, "get", get)
    monkeypatch.setattr(dotenv, "set_key", lambda path, key, value: calls.append(("env", key, value)))
    return calls


def save(body):
    # client.post does not go through the patched httpx.Client.get.
    return client.post("/settings", json=body)


def test_settings_never_return_tokens(saved_tokens):
    response = client.get("/settings")
    assert response.json() == {
        "jira_url": "https://example.atlassian.net",
        "jira_username": "me@example.com",
        "jira_api_token_set": True,
        "github_token_set": True,
    }
    assert "secret" not in response.text


def test_blank_token_keeps_the_saved_one(saved_tokens, jira_calls):
    body = {"jira_url": "https://example.atlassian.net", "jira_username": "me@example.com"}
    assert save(body).status_code == 200
    assert settings.jira_api_token == "jira-secret"
    assert "JIRA_API_TOKEN" not in [call[1] for call in jira_calls]


@pytest.mark.parametrize(
    "body",
    [{"jira_url": "https://evil.example"}, {"jira_username": "other@example.com"}],
)
def test_saved_token_is_not_sent_to_another_account(saved_tokens, jira_calls, body):
    assert save(body).status_code == 400
    assert jira_calls == []


@pytest.mark.parametrize("method", ["GET", "POST", "OPTIONS"])
@pytest.mark.parametrize("origin", ["https://evil.example", "http://localhost:3000", "null"])
def test_other_origins_are_blocked(method, origin):
    response = client.request(method, "/settings", headers={"Origin": origin})
    assert response.status_code == 403
    assert "access-control-allow-origin" not in response.headers


def test_cross_site_request_without_origin_is_blocked():
    headers = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "no-cors"}
    assert client.get("/tickets", headers=headers).status_code == 403


def test_own_ui_and_links_to_it_are_allowed():
    assert client.get("/health", headers={"Origin": "http://localhost:8000"}).status_code == 200
    link = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}
    assert client.get("/ui/", headers=link).status_code == 200


def test_unknown_host_is_rejected():
    assert client.get("/settings", headers={"Host": "evil.example"}).status_code == 400
