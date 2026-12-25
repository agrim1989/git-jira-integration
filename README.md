# Git-Jira Integration

[![CI](https://github.com/agrim1989/git-jira-integration/actions/workflows/ci.yml/badge.svg)](https://github.com/agrim1989/git-jira-integration/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Connect Jira, GitHub, and AI assistants. This project provides two custom [MCP](https://modelcontextprotocol.io) servers and a FastAPI service that can turn a Jira ticket into a proposed solution, a branch, and a pull request.

## Features

- **Jira MCP server:** search, read, create, update, and comment on issues from an MCP client such as Cursor or Claude.
- **GitHub MCP server:** commit and push changes, open pull requests, and check whether one exists.
- **Solution API:** generate an approach plan for a ticket with Groq, or with any MCP server you configure.
- **Jira publishing:** post the solution as a comment and create sub-tasks for stories and epics.
- **Ticket to pull request:** create a branch named after the ticket, generate code, push it, open a pull request, and link it in Jira.
- **Web UI:** a small browser interface served at `/ui`.

## Architecture

```mermaid
flowchart LR
    IDE[Cursor / Claude] -->|MCP| JM[Jira MCP server]
    IDE -->|MCP| GM[GitHub MCP server]
    UI[Web UI] --> API[FastAPI service]
    JM --> J[(Jira)]
    GM --> G[(GitHub)]
    API --> J
    API --> G
    API --> L[Groq]
    API -->|MCP| S[Your MCP server]
```

## Quick start

Requires Python 3.12, Git, and a [Jira API token](https://id.atlassian.com/manage-profile/security/api-tokens).

```bash
git clone https://github.com/agrim1989/git-jira-integration.git
cd git-jira-integration
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then add your own values
uvicorn app.main:app --reload --port 8000
```

- Web UI: http://localhost:8000/ui/
- API docs: http://localhost:8000/docs

> **Security:** this is a local development tool. The API has no login, so don't expose it to a network or deploy it publicly. It never returns saved tokens, rejects requests from other websites, and answers only to `localhost` and `127.0.0.1` unless you set `ALLOWED_HOSTS`.

## Configuration

| Variable | Needed for |
| :--- | :--- |
| `JIRA_URL`, `JIRA_USERNAME`, `JIRA_API_TOKEN` | All Jira features |
| `GROQ_API_KEY`, `GROQ_MODEL` | AI solutions and code generation |
| `GITHUB_TOKEN`, `GITHUB_DEFAULT_REPO_URL` | Branches and pull requests |
| `ALLOWED_HOSTS` | Host names the API answers to (default `localhost,127.0.0.1`) |
| `MCP_SERVERS_JSON`, `DEFAULT_MCP_SERVER_KEY` | Solutions from an MCP server instead of Groq |

See [.env.example](.env.example) for the format.

## Use the MCP servers in Cursor

Copy the servers from [cursor-mcp-config.json](cursor-mcp-config.json) into `~/.cursor/mcp.json`. Replace `python` and the script paths with absolute paths to your virtual environment and this folder, add your credentials, and restart Cursor.

| Server | Tools |
| :--- | :--- |
| `custom-jira` | `get_issue`, `search_issues`, `add_comment`, `create_issue`, `update_issue` |
| `custom-github` | `github_create_pull_request`, `github_check_pr_exists`, `git_commit_and_push_changes` |

To use the community [mcp-atlassian](https://github.com/sooperset/mcp-atlassian) server instead, which also covers Confluence, follow the [setup guide](SETUP_GUIDE.md).

## Main endpoints

| Method | Path | Purpose |
| :--- | :--- | :--- |
| `GET` | `/tickets` | List tickets with JQL |
| `POST` | `/tickets/{ticket_id}/solution` | Generate a solution |
| `POST` | `/tickets/{ticket_id}/solution/post-to-jira` | Generate a solution and post it to Jira |
| `POST` | `/tickets/{ticket_id}/github-flow` | Generate code and open a pull request |
| `POST` | `/mcp/solution` | Ask a chosen MCP server for a solution |

The [API guide](API_README.md) covers request bodies and responses.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests run offline and need no credentials. They start the MCP servers and talk to them over stdio.

## Project structure

```
app/                  FastAPI service: routers, Jira, GitHub, Git, Groq, and MCP clients
custom_mcp_servers/   Jira and GitHub MCP servers
static/               Web UI
tests/                Offline tests
mcp_stub_server.py    Stub MCP server for trying the API without an LLM
```

## Known limitations

- `POST /tickets/{ticket_id}/code-review` depends on a reviewer module that isn't in this repository, so it doesn't work yet.
- The ticket-to-pull-request flow doesn't generate tests. Review generated code before merging it.

## License

[MIT](LICENSE)
