from pydantic import BaseModel
from typing import Any

class AgentRequest(BaseModel):
    user_request: str
    repository_path: str

class AgentEventResponse(BaseModel):
    name: str
    start_time: float
    end_time: float
    duration: float
    success: bool
    metadata: dict


class AgentResponse(BaseModel):
    implementation: Any
    plan: Any
    results: Any
    changes: Any
    repair: Any
    test_result: Any
    rollback_result: Any
    commit_result: Any
    git_status: Any
    git_diff: Any
    repair_attempts: int
    events: list[AgentEventResponse]
    observability: Any