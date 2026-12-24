import os
import subprocess
import sys

from app.config import settings
from app.tools.security import resolve_safe_path

_SAFE_ENV_KEYS = (
    "PATH",
    "PATHEXT",
    "COMSPEC",
    "SYSTEMDRIVE",
    "SYSTEMROOT",
    "WINDIR",
    "TEMP",
    "TMP",
    "TMPDIR",
    "HOME",
    "USERPROFILE",
    "APPDATA",
    "LOCALAPPDATA",
    "PYTHONPATH",
    "VIRTUAL_ENV",
    "LANG",
    "LC_ALL",
)


def _build_safe_env() -> dict[str, str]:
    """Returns a minimal subprocess environment without API keys or host secrets."""
    return {key: os.environ[key] for key in _SAFE_ENV_KEYS if key in os.environ}


def _truncate_output(text: str, max_chars: int = 4000) -> str:
    """Keeps the start and end of long terminal output so key errors and summaries remain visible."""
    if len(text) <= max_chars:
        return text
    if max_chars < 2:
        return text[: max(0, max_chars)]
    half = max_chars // 2
    omitted = len(text) - max_chars
    return f"{text[:half]}\n\n... [omitted {omitted} characters] ...\n\n{text[-half:]}"


def run_tests_raw(repo_path: str, test_path: str | None = None) -> dict:
    """Runs pytest inside `repo_path` with a scrubbed environment and returns a structured result dict."""
    cmd = [sys.executable, "-m", "pytest", "-v"]
    if test_path:
        # Validate test_path stays inside repo_path before passing it to pytest
        safe_target = resolve_safe_path(repo_path, test_path)
        cmd.append(str(safe_target))

    try:
        proc = subprocess.run(
            cmd,
            cwd=repo_path,
            env=_build_safe_env(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=settings.command_timeout,
        )
        combined = (proc.stdout + "\n" + proc.stderr).strip()
        return {
            "success": proc.returncode == 0,
            "return_code": proc.returncode,
            "output": _truncate_output(combined) or "(no output)",
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "return_code": -1,
            "output": f"Error: Tests timed out after {settings.command_timeout} seconds (possible infinite loop).",
        }


def run_tests(repo_path: str, test_path: str | None = None) -> str:
    """LLM-facing wrapper that returns a readable test report string."""
    result = run_tests_raw(repo_path, test_path=test_path)
    status = "PASSED" if result["success"] else "FAILED"
    return f"TEST STATUS: {status} (exit code {result['return_code']})\n{result['output']}"