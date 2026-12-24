import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.agent.state import AgentState


class RunTracer:
    def __init__(self, user_request: str, repo_path: str):
        self.run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
        self.user_request = user_request
        self.repo_path = repo_path
        self._run_start = time.perf_counter()
        self.step_records: list[dict[str, Any]] = []

    def record_step(
        self,
        step: int,
        latency_sec: float,
        tool_calls: list[dict[str, Any]],
        prompt_tokens: int,
        output_tokens: int,
    ) -> None:
        """Logs metrics for a single ReAct step."""
        self.step_records.append(
            {
                "step": step,
                "latency_sec": round(latency_sec, 3),
                "tool_calls": tool_calls,
                "prompt_tokens": prompt_tokens,
                "output_tokens": output_tokens,
            }
        )

    def save(self, state: AgentState, log_dir: str = "logs") -> Path:
        """Writes the full run trace to a JSON file and returns its path."""
        total_duration = round(time.perf_counter() - self._run_start, 3)
        out_dir = Path(log_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        payload = {
            "run_id": self.run_id,
            "user_request": self.user_request,
            "repo_path": self.repo_path,
            "tests_passed": state.tests_passed,
            "total_steps": state.steps,
            "total_duration_sec": total_duration,
            "total_prompt_tokens": state.total_prompt_tokens,
            "total_output_tokens": state.total_output_tokens,
            "modified_files": state.modified_files,
            "rolled_back_files": state.rolled_back_files,
            "commit_result": state.commit_result,
            "final_response": state.final_response,
            "steps": self.step_records,
        }

        trace_path = out_dir / f"trace_{self.run_id}.json"
        trace_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return trace_path