from dataclasses import dataclass, field
from typing import Any
from google.genai import types


@dataclass
class AgentState:
    user_request: str
    repo_path: str
    messages: list[types.Content] = field(default_factory=list)
    steps: int = 0
    modified_files: list[str] = field(default_factory=list)
    total_prompt_tokens: int = 0
    total_output_tokens: int = 0
    final_response: str = ""
    tests_passed: bool = False
    test_output: str = ""
    diff: str = ""
    rolled_back_files: list[str] = field(default_factory=list)
    commit_result: dict[str, Any] | None = None
    trace_path: str = ""