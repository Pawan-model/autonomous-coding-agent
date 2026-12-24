import argparse
from pathlib import Path

from app.agent.loop import run_agent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Autonomous Coding Agent.")
    parser.add_argument("--repo", required=True, help="Path to the target repository.")
    parser.add_argument("--task", required=True, help="Coding task for the agent.")
    parser.add_argument("--max-steps", type=int, default=None, help="Maximum agent steps.")
    parser.add_argument(
        "--auto-commit",
        action="store_true",
        help="Automatically git commit changes if tests pass.",
    )
    args = parser.parse_args()

    repo_path = str(Path(args.repo).resolve())
    state = run_agent(
        user_request=args.task,
        repo_path=repo_path,
        max_steps=args.max_steps,
        auto_commit=args.auto_commit,
    )

    print("\n" + "=" * 50)
    print("RUN SUMMARY")
    print("=" * 50)
    print(f"Steps taken:    {state.steps}")
    print(f"Tests passed:   {state.tests_passed}")
    print(f"Modified files: {state.modified_files}")
    if state.rolled_back_files:
        print(f"Rolled back:    {state.rolled_back_files}")
    if state.commit_result:
        print(f"Git commit:     {state.commit_result}")
    print(f"Tokens used:    {state.total_prompt_tokens} in / {state.total_output_tokens} out")

    if state.diff:
        print("\nDiff:\n" + state.diff)

    print("\nFinal Response:\n" + state.final_response)


if __name__ == "__main__":
    main()