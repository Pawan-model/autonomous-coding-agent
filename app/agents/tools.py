from google.genai import types
from app.tools.repository_tools import (
    scan_repository_tool,
    get_repository_tree_tool,
    search_code_tool,
    read_file_tool,
)

repository_tools = types.Tool(
    function_declarations=[
        {
            "name": "scan_repository",
            "description": "Scans a repository and returns metadata about supported files.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the repository."
                    }
                },
                "required": ["path"]
            }
        },
        {
            "name": "get_repository_tree",
            "description": "Returns the directory and file structure of a repository.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the repository."
                    }
                },
                "required": ["path"]
            }
        },
        {
            "name": "search_code",
            "description": "Searches supported repository files for a query and returns matching lines.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the repository."
                    },
                    "query": {
                        "type": "string",
                        "description": "Text or code to search for."
                    }
                },
                "required": ["path", "query"]
            }
        },
        {
            "name": "read_file",
            "description": "Reads the complete contents of a specific file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file."
                    }
                },
                "required": ["file_path"]
            }
        }
    ]
)




available_tools = {
    "scan_repository": scan_repository_tool,
    "get_repository_tree": get_repository_tree_tool,
    "search_code": search_code_tool,
    "read_file": read_file_tool,
}