import subprocess


def _run_git(repo_path: str, args: list[str]) -> dict:
    """Runs a git command inside `repo_path` and returns a structured result."""
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo_path,
            capture_output=True,
            text=True,
        )
        return {
            "success": proc.returncode == 0,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }
    except FileNotFoundError:
        return {"success": False, "stdout": "", "stderr": "git is not installed."}


def is_git_repo(repo_path: str) -> bool:
    """Returns True if `repo_path` is inside a valid Git repository."""
    return _run_git(repo_path, ["rev-parse", "--is-inside-work-tree"])["success"]


def get_git_status(repo_path: str) -> str:
    """Returns short git status output (e.g., 'M math_utils.py')."""
    res = _run_git(repo_path, ["status", "--short"])
    return res["stdout"] if res["success"] else f"Git error: {res['stderr']}"


def get_git_diff(repo_path: str) -> str:
    """Returns the unified git diff of all unstaged changes."""
    res = _run_git(repo_path, ["diff"])
    return res["stdout"] if res["success"] else ""


def git_commit(repo_path: str, file_paths: list[str], message: str) -> dict:
    """Stages the given files and creates a git commit."""
    if not file_paths:
        return {"success": False, "error": "No files to commit."}

    add_res = _run_git(repo_path, ["add", *file_paths])
    if not add_res["success"]:
        return {"success": False, "error": add_res["stderr"]}

    commit_res = _run_git(repo_path, ["commit", "-m", message])
    return {
        "success": commit_res["success"],
        "stdout": commit_res["stdout"],
        "error": commit_res["stderr"] if not commit_res["success"] else "",
    }