from app.agents.llm import generate_response
import json

def review_code_change(task: str,file_path: str,original_content: str,new_content: str) -> dict:
    prompt = f"""
You are a senior software engineer reviewing a proposed code change.

Your job is to determine whether the proposed change should be accepted.

USER TASK:
{task}

FILE PATH:
{file_path}

ORIGINAL FILE CONTENT:
{original_content}

PROPOSED NEW FILE CONTENT:
{new_content}

Review the proposed change carefully.

Check the following:

1. Does the proposed code correctly satisfy the user's task?
2. Does it preserve existing functionality that is unrelated to the task?
3. Does it introduce any obvious bugs or incorrect behavior?
4. Does it introduce unnecessary changes?
5. Does it follow the existing architecture and coding style?
6. Does it introduce dependencies, functions, files, or assumptions that were not requested?
7. Does it create obvious security, reliability, or maintainability problems?
8. If the requested task cannot be correctly implemented with the proposed change, reject it.

Do NOT generate replacement code.
Do NOT modify the proposed code.
Only review the proposed change.

Return ONLY valid JSON in exactly this structure:

{{
    "approved": true,
    "issues": [],
    "summary": "Brief explanation of why the change is acceptable."
}}

If the change should be rejected, return:

{{
    "approved": false,
    "issues": [
        "Description of the first issue",
        "Description of the second issue"
    ],
    "summary": "Brief explanation of why the change should be rejected."
}}

The "issues" field must always be a list of strings.
The "approved" field must always be a boolean.
The "summary" field must always be a string.
Do not include Markdown code fences or any text outside the JSON.
"""
    response = generate_response(prompt)
    reviewer= json.loads(response)
    return reviewer