"""Keep tests offline: never pick up real credentials from the environment."""
import pytest

from app.config import settings


@pytest.fixture(autouse=True)
def no_credentials(monkeypatch):
    for name in (
        "jira_url",
        "jira_username",
        "jira_api_token",
        "github_token",
        "github_default_repo_url",
        "groq_api_key",
        "default_mcp_server_key",
    ):
        monkeypatch.setattr(settings, name, "")
    monkeypatch.setattr(settings, "mcp_servers_json", "[]")
