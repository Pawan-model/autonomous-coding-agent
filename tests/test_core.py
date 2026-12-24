import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from google.genai import types
from pydantic import ValidationError

from app.agent.loop import run_agent
from app.agent.state import AgentState
from app.api.server import RunRequest, execute_agent_run, health_check
from app.observability.tracer import RunTracer
from app.tools.filesystem import edit_file
from app.tools.security import resolve_safe_path
from app.workspace.git_ops import get_git_diff, git_commit, is_git_repo
from app.workspace.manager import WorkspaceManager
from app.tools.terminal import _build_safe_env, _truncate_output, run_tests_raw

def test_resolve_safe_path_allows_nested_file(tmp_path: Path):
    target = resolve_safe_path(str(tmp_path), "pkg/module.py")
    assert target == (tmp_path / "pkg" / "module.py").resolve()


def test_resolve_safe_path_blocks_traversal(tmp_path: Path):
    with pytest.raises(ValueError):
        resolve_safe_path(str(tmp_path), "../outside.py")


def test_resolve_safe_path_blocks_absolute_escape(tmp_path: Path):
    outside = str((tmp_path.parent / "outside.py").resolve())
    with pytest.raises(ValueError):
        resolve_safe_path(str(tmp_path), outside)


def test_edit_file_replaces_unique_match(tmp_path: Path):
    f = tmp_path / "sample.py"
    f.write_text("def f():\n    return 1\n", encoding="utf-8")

    result = edit_file(str(tmp_path), "sample.py", "return 1", "return 2")
    assert result.startswith("Successfully")
    assert f.read_text(encoding="utf-8") == "def f():\n    return 2\n"


def test_edit_file_empty_and_nonempty_guards(tmp_path: Path):
    empty = tmp_path / "empty.py"
    empty.write_text("", encoding="utf-8")
    assert edit_file(str(tmp_path), "empty.py", "", "x = 1\n").startswith("Successfully")
    assert empty.read_text(encoding="utf-8") == "x = 1\n"

    err = edit_file(str(tmp_path), "empty.py", "", "y = 2\n")
    assert "cannot be empty" in err


def test_edit_file_rejects_missing_and_duplicate_matches(tmp_path: Path):
    f = tmp_path / "dup.py"
    f.write_text("a = 1\na = 1\n", encoding="utf-8")

    assert "not found" in edit_file(str(tmp_path), "dup.py", "b = 2", "b = 3")
    assert "matched 2 times" in edit_file(str(tmp_path), "dup.py", "a = 1", "a = 2")


def test_workspace_manager_preserves_first_snapshot_and_rolls_back(tmp_path: Path):
    existing = tmp_path / "mod.py"
    existing.write_text("v1\n", encoding="utf-8")
    created = tmp_path / "new.py"

    manager = WorkspaceManager(str(tmp_path))
    manager.snapshot_file("mod.py")
    existing.write_text("v2\n", encoding="utf-8")

    # Second snapshot call must not overwrite v1
    manager.snapshot_file("mod.py")
    existing.write_text("v3\n", encoding="utf-8")

    manager.snapshot_file("new.py")
    created.write_text("temp = True\n", encoding="utf-8")

    diff = manager.get_diff()
    assert "-v1" in diff
    assert "+v3" in diff
    assert "+temp = True" in diff

    rolled_back = manager.rollback()
    assert set(rolled_back) == {"mod.py", "new.py"}
    assert existing.read_text(encoding="utf-8") == "v1\n"
    assert not created.exists()


def test_git_ops_handles_non_git_directory(tmp_path: Path):
    assert is_git_repo(str(tmp_path)) is False
    assert get_git_diff(str(tmp_path)) == ""
    assert git_commit(str(tmp_path), [], "msg")["success"] is False


def test_tracer_writes_valid_json(tmp_path: Path):
    tracer = RunTracer(user_request="Fix bug", repo_path=str(tmp_path))
    tracer.record_step(
        step=1,
        latency_sec=0.4567,
        tool_calls=[{"name": "get_tree", "args": {}}],
        prompt_tokens=100,
        output_tokens=20,
    )
    state = AgentState(
        user_request="Fix bug",
        repo_path=str(tmp_path),
        steps=1,
        total_prompt_tokens=100,
        total_output_tokens=20,
        tests_passed=True,
    )
    path = tracer.save(state, log_dir=str(tmp_path / "logs"))
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["tests_passed"] is True
    assert data["total_steps"] == 1
    assert data["steps"][0]["latency_sec"] == 0.457
    assert data["steps"][0]["tool_calls"] == [{"name": "get_tree", "args": {}}]


def test_api_health_and_validation(tmp_path: Path):
    assert health_check() == {"status": "ok"}

    with pytest.raises(ValidationError):
        RunRequest(repo_path=str(tmp_path), task="")
    with pytest.raises(ValidationError):
        RunRequest(repo_path=str(tmp_path), task="fix", max_steps=0)
    with pytest.raises(ValidationError):
        RunRequest(repo_path=str(tmp_path), task="fix", max_steps=51)

    missing = RunRequest(repo_path=str(tmp_path / "missing_dir"), task="fix")
    with pytest.raises(HTTPException) as exc:
        execute_agent_run(missing)
    assert exc.value.status_code == 400


def test_run_agent_rolls_back_on_failed_tests(tmp_path: Path, monkeypatch):
    calc = tmp_path / "calc.py"
    calc.write_text("def f():\n    return 1\n", encoding="utf-8")
    (tmp_path / "test_calc.py").write_text(
        "from calc import f\n\ndef test_f():\n    assert f() == 1\n",
        encoding="utf-8",
    )

    responses = iter([
        SimpleNamespace(
            content=types.Content(
                role="model",
                parts=[types.Part.from_text(text="Editing calc.py")],
            ),
            tool_calls=[
                SimpleNamespace(
                    name="edit_file",
                    args={
                        "file_path": "calc.py",
                        "old_text": "return 1",
                        "new_text": "return 999",
                    },
                )
            ],
            text="",
            prompt_tokens=10,
            output_tokens=5,
        ),
        SimpleNamespace(
            content=types.Content(
                role="model",
                parts=[types.Part.from_text(text="Done")],
            ),
            tool_calls=[],
            text="Done",
            prompt_tokens=12,
            output_tokens=3,
        ),
    ])

    class FakeLLM:
        def generate(self, messages, system_instruction, tools):
            return next(responses)

    monkeypatch.chdir(tmp_path)  # Keep trace JSON inside tmp_path instead of repo logs/
    monkeypatch.setattr("app.agent.loop.LLMClient", FakeLLM)

    state = run_agent(
        user_request="Break f()",
        repo_path=str(tmp_path),
        max_steps=5,
        auto_commit=False,
    )

    assert state.tests_passed is False
    assert state.modified_files == ["calc.py"]
    assert state.rolled_back_files == ["calc.py"]
    assert "-    return 1" in state.diff
    assert "+    return 999" in state.diff
    assert calc.read_text(encoding="utf-8") == "def f():\n    return 1\n"
    assert (tmp_path / state.trace_path).is_file()

def test_build_safe_env_strips_secrets(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secret-gemini-key")
    monkeypatch.setenv("CUSTOM_TOKEN", "secret-custom-token")
    env = _build_safe_env()
    assert "GEMINI_API_KEY" not in env
    assert "CUSTOM_TOKEN" not in env
    assert "PATH" in env


def test_truncate_output_keeps_head_and_tail():
    assert _truncate_output("hello", max_chars=20) == "hello"

    long_text = "A" * 100 + "M" * 50 + "Z" * 100
    truncated = _truncate_output(long_text, max_chars=40)
    assert truncated.startswith("A" * 20)
    assert truncated.endswith("Z" * 20)
    assert "[omitted 210 characters]" in truncated
    assert _truncate_output("abcdef", max_chars=1) == "a"


def test_run_tests_raw_scrubs_env_and_blocks_escape(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "should-not-leak")
    (tmp_path / "test_env.py").write_text(
        "import os\n\n"
        "def test_no_secret():\n"
        "    assert 'GEMINI_API_KEY' not in os.environ\n",
        encoding="utf-8",
    )

    result = run_tests_raw(str(tmp_path))
    assert result["success"] is True

    with pytest.raises(ValueError):
        run_tests_raw(str(tmp_path), test_path="../outside.py")