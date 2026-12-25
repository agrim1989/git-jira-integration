from app.services.code_gen_service import _parse_files_json
from app.services.jira_service import _adf_to_markdown, parse_suggested_subtasks


def test_adf_to_markdown():
    doc = {
        "type": "doc",
        "content": [
            {"type": "heading", "attrs": {"level": 2}, "content": [{"type": "text", "text": "Goal"}]},
            {
                "type": "paragraph",
                "content": [{"type": "text", "text": "Ship", "marks": [{"type": "strong"}]}],
            },
        ],
    }
    assert _adf_to_markdown(doc).strip() == "## Goal\n\n**Ship**"


def test_parse_suggested_subtasks():
    text = "Suggested sub-tasks:\n1. Add model | Create the table\n2. Add endpoint | Expose it\n"
    tasks = parse_suggested_subtasks(text)
    assert [(t.summary, t.description) for t in tasks] == [
        ("Add model", "Create the table"),
        ("Add endpoint", "Expose it"),
    ]


def test_parse_files_json_accepts_fenced_output():
    raw = '```json\n{"files": [{"path": "a.py", "content": "x = 1"}]}\n```'
    assert _parse_files_json(raw) == [{"path": "a.py", "content": "x = 1"}]


def test_parse_files_json_ignores_invalid_output():
    assert _parse_files_json("sorry, no JSON") == []
