import pytest

from app.services.git_service import _auth_url, apply_changes, normalize_branch_name
from app.services.github_service import parse_repo_owner_name


@pytest.mark.parametrize(
    ("ticket_id", "expected"),
    [("PROJ-123", "PROJ-123"), (" PROJ 1/a ", "PROJ-1-a"), ("", "branch")],
)
def test_normalize_branch_name(ticket_id, expected):
    assert normalize_branch_name(ticket_id) == expected


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/owner/repo.git",
        "https://github.com/owner/repo",
        "git@github.com:owner/repo.git",
    ],
)
def test_parse_repo_owner_name(url):
    assert parse_repo_owner_name(url) == ("owner", "repo")


def test_parse_repo_owner_name_rejects_other_text():
    assert parse_repo_owner_name("not a url") is None


def test_auth_url_replaces_existing_credentials():
    url = _auth_url("https://old@github.com/owner/repo.git", "new")
    assert url == "https://new@github.com/owner/repo.git"


def test_apply_changes_stays_inside_the_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    apply_changes(
        repo,
        [
            {"path": "src/app.py", "content": "ok"},
            {"path": "../escape.py", "content": "no"},
            {"path": str(tmp_path / "absolute.py"), "content": "no"},
        ],
    )
    assert (repo / "src/app.py").read_text() == "ok"
    assert [p.name for p in tmp_path.iterdir()] == ["repo"]
