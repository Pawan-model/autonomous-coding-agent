import difflib
from pathlib import Path

from app.tools.security import resolve_safe_path
from app.workspace.git_ops import get_git_diff, is_git_repo


class WorkspaceManager:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
        # Maps relative file_path -> original text (str) or None if the file was newly created
        self._snapshots: dict[str, str | None] = {}

    def snapshot_file(self, file_path: str) -> None:
        """Saves the original state of a file before its first modification."""
        # Never overwrite an existing snapshot — we always want the pre-run original
        if file_path in self._snapshots:
            return

        target = resolve_safe_path(self.repo_path, file_path)
        if target.is_file():
            self._snapshots[file_path] = target.read_text(encoding="utf-8")
        else:
            self._snapshots[file_path] = None

    def rollback(self) -> list[str]:
        """Restores all modified files and deletes any newly created files."""
        rolled_back: list[str] = []

        for file_path, original_content in self._snapshots.items():
            target = resolve_safe_path(self.repo_path, file_path)
            if original_content is None:
                # File did not exist before the run -> delete it
                target.unlink(missing_ok=True)
            else:
                # File existed before the run -> restore original content
                target.write_text(original_content, encoding="utf-8")
            rolled_back.append(file_path)

        return rolled_back

    def get_diff(self) -> str:
        """Returns a unified diff of all changes (uses git diff if available, else difflib)."""
        if is_git_repo(self.repo_path):
            git_diff = get_git_diff(self.repo_path)
            if git_diff:
                return git_diff

        diffs: list[str] = []
        for file_path, original_content in self._snapshots.items():
            target = resolve_safe_path(self.repo_path, file_path)
            current_content = target.read_text(encoding="utf-8") if target.is_file() else ""
            before_lines = (original_content or "").splitlines(keepends=True)
            after_lines = current_content.splitlines(keepends=True)

            diff_lines = difflib.unified_diff(
                before_lines,
                after_lines,
                fromfile=f"a/{file_path}",
                tofile=f"b/{file_path}",
            )
            diffs.append("".join(diff_lines))

        return "\n".join(d for d in diffs if d).strip()