import os
from pathlib import Path

from app.tools.security import resolve_safe_path

IGNORE_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache"}
SUPPORTED_EXTS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".cpp", ".c", ".h",
    ".go", ".rs", ".md", ".json", ".yaml", ".yml", ".toml", ".txt",
}


def get_tree(repo_path: str) -> str:
    """Returns a clean, indented directory tree of the repository."""
    root = Path(repo_path).resolve()
    lines: list[str] = [f"{root.name}/"]

    def _walk(directory: Path, prefix: str = "") -> None:
        entries = sorted(
            [e for e in directory.iterdir() if e.name not in IGNORE_DIRS and not e.name.startswith(".")],
            key=lambda p: (not p.is_dir(), p.name.lower()),
        )
        for idx, entry in enumerate(entries):
            is_last = idx == len(entries) - 1
            connector = "└── " if is_last else "├── "
            if entry.is_dir():
                lines.append(f"{prefix}{connector}{entry.name}/")
                extension = "    " if is_last else "│   "
                _walk(entry, prefix + extension)
            elif entry.suffix in SUPPORTED_EXTS:
                lines.append(f"{prefix}{connector}{entry.name}")

    _walk(root)
    return "\n".join(lines)


def search_code(repo_path: str, query: str, max_results: int = 50) -> str:
    """Searches supported files for a case-insensitive substring and returns matching lines."""
    root = Path(repo_path).resolve()
    matches: list[str] = []
    query_lower = query.lower()

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in IGNORE_DIRS and not d.startswith(".")]
        for filename in sorted(filenames):
            file_path = Path(dirpath) / filename
            if file_path.suffix not in SUPPORTED_EXTS:
                continue
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            rel_path = file_path.relative_to(root).as_posix()
            for line_num, line in enumerate(content.splitlines(), start=1):
                if query_lower in line.lower():
                    matches.append(f"{rel_path}:{line_num}: {line.strip()}")
                    if len(matches) >= max_results:
                        matches.append(f"... (truncated at {max_results} matches)")
                        return "\n".join(matches)

    return "\n".join(matches) if matches else f"No matches found for '{query}'."


def read_file(
    repo_path: str,
    file_path: str,
    start_line: int = 1,
    end_line: int | None = None,
) -> str:
    """Reads a file with line numbers and optional start/end line slicing."""
    target = resolve_safe_path(repo_path, file_path)
    if not target.is_file():
        return f"Error: File '{file_path}' does not exist."

    lines = target.read_text(encoding="utf-8", errors="ignore").splitlines()
    total_lines = len(lines)

    start = max(1, start_line)
    end = min(total_lines, end_line) if end_line is not None else total_lines

    selected = lines[start - 1 : end]
    numbered = [f"{i} | {line}" for i, line in enumerate(selected, start=start)]
    header = f"File: {file_path} (lines {start}-{end} of {total_lines})"
    return header + "\n" + "\n".join(numbered)


def edit_file(repo_path: str, file_path: str, old_text: str, new_text: str) -> str:
    """Replaces an exact, unique occurrence of `old_text` with `new_text`."""
    target = resolve_safe_path(repo_path, file_path)
    if not target.is_file():
        return f"Error: File '{file_path}' does not exist. Use create_file to make a new file."

    content = target.read_text(encoding="utf-8")

    # Handle empty old_text explicitly
    if old_text == "":
        if content == "":
            target.write_text(new_text, encoding="utf-8")
            return f"Successfully updated empty file '{file_path}'."
        return f"Error: `old_text` cannot be empty for non-empty file '{file_path}'."

    occurrences = content.count(old_text)
    if occurrences == 0:
        return f"Error: `old_text` not found in '{file_path}'. Re-read the file to check exact whitespace/indentation."
    if occurrences > 1:
        return (
            f"Error: `old_text` matched {occurrences} times in '{file_path}'. "
            "Include more surrounding lines so the match is unique."
        )

    updated = content.replace(old_text, new_text, 1)
    target.write_text(updated, encoding="utf-8")
    return f"Successfully updated '{file_path}'."

def create_file(repo_path: str, file_path: str, content: str) -> str:
    """Creates a new file (and any missing parent directories)."""
    target = resolve_safe_path(repo_path, file_path)
    if target.exists():
        return f"Error: File '{file_path}' already exists. Use edit_file to modify it."

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Successfully created '{file_path}'."