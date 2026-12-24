from typing import Any
from google.genai import types

from app.tools.filesystem import (
    create_file,
    edit_file,
    get_tree,
    read_file,
    search_code,
)
from app.tools.terminal import run_tests


def get_tool_declarations() -> list[types.Tool]:
    """Returns the Gemini tool schemas for all 6 agent tools."""
    return [
        types.Tool(
            function_declarations=[
                {
                    "name": "get_tree",
                    "description": "Returns the directory and file tree of the repository.",
                    "parameters": {"type": "object", "properties": {}},
                },
                {
                    "name": "search_code",
                    "description": "Searches repository files for a text query and returns matching file paths and line numbers.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Text or symbol name to search for.",
                            }
                        },
                        "required": ["query"],
                    },
                },
                {
                    "name": "read_file",
                    "description": "Reads a file with line numbers. Use start_line and end_line for large files.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "Relative path to the file inside the repository.",
                            },
                            "start_line": {
                                "type": "integer",
                                "description": "1-based starting line number (optional).",
                            },
                            "end_line": {
                                "type": "integer",
                                "description": "1-based ending line number (optional).",
                            },
                        },
                        "required": ["file_path"],
                    },
                },
                {
                    "name": "edit_file",
                    "description": "Replaces one exact, unique block of text in an existing file.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "Relative path to the file to edit.",
                            },
                            "old_text": {
                                "type": "string",
                                "description": "Exact existing text to replace (must match uniquely).",
                            },
                            "new_text": {
                                "type": "string",
                                "description": "New text to replace old_text with.",
                            },
                        },
                        "required": ["file_path", "old_text", "new_text"],
                    },
                },
                {
                    "name": "create_file",
                    "description": "Creates a brand-new file with the given content.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "Relative path for the new file.",
                            },
                            "content": {
                                "type": "string",
                                "description": "Complete text content for the new file.",
                            },
                        },
                        "required": ["file_path", "content"],
                    },
                },
                {
                    "name": "run_tests",
                    "description": "Runs pytest inside the repository and returns pass/fail status and output.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "test_path": {
                                "type": "string",
                                "description": "Optional relative path to a specific test file.",
                            }
                        },
                    },
                },
            ]
        )
    ]


TOOL_MAP = {
    "get_tree": get_tree,
    "search_code": search_code,
    "read_file": read_file,
    "edit_file": edit_file,
    "create_file": create_file,
    "run_tests": run_tests,
}


def execute_tool(repo_path: str, name: str, args: dict[str, Any]) -> str:
    """Safely dispatches a tool call by injecting `repo_path` and catching errors."""
    func = TOOL_MAP.get(name)
    if func is None:
        return f"Error: Unknown tool '{name}'."

    try:
        return func(repo_path=repo_path, **args)
    except Exception as e:
        return f"Tool error ({name}): {type(e).__name__}: {e}"