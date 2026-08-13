from app.agents.llm import generate_response

def generate_code_change(
    task: str,
    file_path: str,
    current_content: str,
    requested_changes: list
) -> str:
    prompt=f"""You are the code-generation component of an autonomous coding agent.

Your job is to modify an existing source file according to the user's task and the requested implementation changes.

USER TASK:
{task}

FILE:
{file_path}

CURRENT FILE CONTENT:
{current_content}

REQUESTED CHANGES:
{requested_changes}

Instructions:

1. Carefully understand the existing implementation before changing it.
2. Apply ONLY the requested changes.
3. Preserve existing functionality that is unrelated to the task.
4. Preserve the existing architecture and coding style where possible.
5. Do not invent dependencies or files.
6. Do not remove functionality unless the requested changes require it.
7. Return the COMPLETE updated contents of the file.
8. Do not explain the changes.
9. Do not use Markdown code fences.
10. Your entire response must consist only of the updated file contents."""

    response=generate_response(prompt)
    return response
   