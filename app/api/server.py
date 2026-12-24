from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agent.loop import run_agent

app = FastAPI(
    title="Autonomous Coding Agent API",
    version="1.0.0",
)


class RunRequest(BaseModel):
    repo_path: str = Field(..., description="Local path to the target repository.")
    task: str = Field(..., min_length=1, description="Coding task for the agent to solve.")
    max_steps: int | None = Field(default=None, ge=1, le=50, description="Optional maximum ReAct steps.")
    auto_commit: bool = Field(default=False, description="Commit changes automatically if tests pass.")


class RunResponse(BaseModel):
    tests_passed: bool
    steps: int
    modified_files: list[str]
    rolled_back_files: list[str]
    total_prompt_tokens: int
    total_output_tokens: int
    diff: str
    final_response: str
    trace_path: str
    commit_result: dict[str, Any] | None = None


@app.get("/health")
def health_check() -> dict[str, str]:
    """Lightweight liveness check that does not call the LLM."""
    return {"status": "ok"}


@app.post("/run", response_model=RunResponse)
def execute_agent_run(request: RunRequest) -> RunResponse:
    """Validates the target repository path and executes one autonomous agent run."""
    resolved_repo = Path(request.repo_path).resolve()
    if not resolved_repo.is_dir():
        raise HTTPException(
            status_code=400,
            detail=f"Repository directory does not exist: '{request.repo_path}'",
        )

    try:
        state = run_agent(
            user_request=request.task,
            repo_path=str(resolved_repo),
            max_steps=request.max_steps,
            auto_commit=request.auto_commit,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Agent execution failed: {type(exc).__name__}: {exc}",
        ) from exc

    return RunResponse(
        tests_passed=state.tests_passed,
        steps=state.steps,
        modified_files=state.modified_files,
        rolled_back_files=state.rolled_back_files,
        total_prompt_tokens=state.total_prompt_tokens,
        total_output_tokens=state.total_output_tokens,
        diff=state.diff,
        final_response=state.final_response,
        trace_path=state.trace_path,
        commit_result=state.commit_result,
    )