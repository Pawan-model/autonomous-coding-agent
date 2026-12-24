import time
from google.genai import types

from app.agent.prompts import SYSTEM_PROMPT
from app.agent.state import AgentState
from app.config import settings
from app.llm.client import LLMClient
from app.observability.tracer import RunTracer
from app.tools.registry import execute_tool, get_tool_declarations
from app.tools.terminal import run_tests_raw
from app.workspace.git_ops import git_commit, is_git_repo
from app.workspace.manager import WorkspaceManager


def run_agent(
    user_request: str,
    repo_path: str,
    max_steps: int | None = None,
    auto_commit: bool = False,
) -> AgentState:
    """Runs the core ReAct loop with snapshot safety, rollback, and JSON tracing."""
    limit = max_steps or settings.max_steps
    state = AgentState(user_request=user_request, repo_path=repo_path)
    workspace = WorkspaceManager(repo_path)
    tracer = RunTracer(user_request=user_request, repo_path=repo_path)
    llm = LLMClient()
    tools = get_tool_declarations()

    state.messages.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_request)],
        )
    )

    try:
        for step in range(1, limit + 1):
            step_start = time.perf_counter()
            state.steps = step
            print(f"\n--- Step {step}/{limit} ---")

            response = llm.generate(
                messages=state.messages,
                system_instruction=SYSTEM_PROMPT,
                tools=tools,
            )

            state.total_prompt_tokens += response.prompt_tokens
            state.total_output_tokens += response.output_tokens
            state.messages.append(response.content)

            if not response.tool_calls:
                state.final_response = response.text
                tracer.record_step(
                    step=step,
                    latency_sec=time.perf_counter() - step_start,
                    tool_calls=[],
                    prompt_tokens=response.prompt_tokens,
                    output_tokens=response.output_tokens,
                )
                print("[Agent] Finished.")
                break

            tool_response_parts: list[types.Part] = []
            step_tool_logs: list[dict] = []

            for tool_call in response.tool_calls:
                print(f"[Tool] {tool_call.name}({tool_call.args})")
                step_tool_logs.append({"name": tool_call.name, "args": tool_call.args})

                if tool_call.name in {"edit_file", "create_file"}:
                    target_file = tool_call.args.get("file_path")
                    if target_file:
                        try:
                            workspace.snapshot_file(target_file)
                        except ValueError:
                            pass

                result_text = execute_tool(repo_path, tool_call.name, tool_call.args)

                if tool_call.name in {"edit_file", "create_file"} and result_text.startswith("Successfully"):
                    file_path = tool_call.args.get("file_path")
                    if file_path and file_path not in state.modified_files:
                        state.modified_files.append(file_path)

                tool_response_parts.append(
                    types.Part.from_function_response(
                        name=tool_call.name,
                        response={"result": result_text},
                    )
                )

            tracer.record_step(
                step=step,
                latency_sec=time.perf_counter() - step_start,
                tool_calls=step_tool_logs,
                prompt_tokens=response.prompt_tokens,
                output_tokens=response.output_tokens,
            )

            state.messages.append(
                types.Content(
                    role="user",
                    parts=tool_response_parts,
                )
            )
        else:
            state.final_response = f"Stopped: reached maximum step limit ({limit})."
    except Exception as exc:
        state.final_response = f"Aborted: {type(exc).__name__}: {exc}"
        if state.modified_files:
            print("[Rollback] Agent aborted with error. Reverting modified files...")
            state.diff = workspace.get_diff()
            state.rolled_back_files = workspace.rollback()
        saved_trace = tracer.save(state)
        state.trace_path = str(saved_trace)
        print(f"[Trace] Saved to {state.trace_path}")
        raise

    print("\n[Verify] Running final pytest check...")
    final_test = run_tests_raw(repo_path)
    state.tests_passed = final_test["success"]
    state.test_output = final_test["output"]

    state.diff = workspace.get_diff()

    if state.tests_passed:
        if auto_commit and state.modified_files and is_git_repo(repo_path):
            print("[Git] Committing verified changes...")
            state.commit_result = git_commit(
                repo_path=repo_path,
                file_paths=state.modified_files,
                message=f"Agent: {user_request[:60]}",
            )
    else:
        if state.modified_files:
            print("[Rollback] Tests failed. Reverting modified files...")
            state.rolled_back_files = workspace.rollback()

    saved_trace = tracer.save(state)
    state.trace_path = str(saved_trace)
    print(f"[Trace] Saved to {state.trace_path}")

    return state