from pathlib import Path


def resolve_safe_path(repo_path: str, file_path: str) -> Path:
    """
    Resolves `file_path` relative to `repo_path` and guarantees
    the resulting path stays inside `repo_path`.
    """
    repo_root = Path(repo_path).resolve()
    target = (repo_root / file_path).resolve()

    try:
        target.relative_to(repo_root)
    except ValueError:
        raise ValueError(
            f"Access denied: '{file_path}' resolves outside the repository root."
        )

    return target