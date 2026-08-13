import difflib


def generate_diff(original_content: str, new_content: str) -> str:
    original_lines = original_content.splitlines(keepends=True)
    new_lines = new_content.splitlines(keepends=True)

    diff = difflib.unified_diff(
        original_lines,
        new_lines,
        fromfile="original",
        tofile="modified"
    )

    return "".join(diff)