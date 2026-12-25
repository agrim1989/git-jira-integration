"""Exercise the real MCP client and servers over stdio, without any LLM or network."""
import asyncio
import json
import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.config import settings
from app.models import TicketDetail
from app.services.mcp_service import call_mcp_solution

ROOT = Path(__file__).resolve().parent.parent


def test_api_client_gets_a_solution_from_the_stub_server(monkeypatch):
    server = {"key": "stub", "command": sys.executable, "args": ["mcp_stub_server.py"]}
    monkeypatch.setattr(settings, "mcp_servers_json", json.dumps([server]))
    ticket = TicketDetail(key="PROJ-1", summary="Fix login")

    async def run():
        return await asyncio.wait_for(
            call_mcp_solution(ticket, mcp_server_key="stub", question="Why?"), timeout=30
        )

    answer = asyncio.run(run())
    assert "PROJ-1" in answer
    assert "Why?" in answer


@pytest.mark.parametrize(
    ("script", "expected"),
    [
        (
            "jira_server.py",
            {"get_issue", "search_issues", "add_comment", "create_issue", "update_issue"},
        ),
        (
            "github_server.py",
            {
                "github_create_pull_request",
                "github_check_pr_exists",
                "git_commit_and_push_changes",
            },
        ),
    ],
)
def test_custom_servers_expose_their_tools(script, expected):
    params = StdioServerParameters(
        command=sys.executable, args=[f"custom_mcp_servers/{script}"], cwd=str(ROOT)
    )

    async def list_tools():
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return {tool.name for tool in (await session.list_tools()).tools}

    assert asyncio.run(asyncio.wait_for(list_tools(), timeout=30)) == expected
