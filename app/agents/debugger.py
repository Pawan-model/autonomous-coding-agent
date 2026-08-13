from app.agents.llm import generate_response
import json

def analyze_test_failure(task: str,implementation: dict,test_result: dict) -> dict:
    prompt=f"""You are the debugging component of an autonomous coding agent.

Your job is to analyze a failed test run after a code change and determine the likely root cause and the specific changes needed to fix it.

ORIGINAL USER TASK:
{task}

IMPLEMENTATION THAT WAS ATTEMPTED:
{implementation}

TEST RESULT:
{test_result}

Requirements:

1. Analyze the test failure carefully.
2. Identify the most likely root cause of the failure.
3. Distinguish the actual failure from unrelated warnings or output.
4. Identify which file or files are likely responsible, but only use information supported by the provided context.
5. Propose specific, concrete changes that should be made to fix the failure.
6. Do not write code.
7. Do not invent files, functions, dependencies, or errors that are not supported by the provided information.
8. Do not assume that the implementation is correct simply because the original task was reasonable.
9. Return ONLY valid JSON.
10. Do not use Markdown code fences.
11. Only include files that are supported by the implementation context or test failure. If no specific file can be identified with reasonable confidence, return an empty files list.

Return exactly this structure:

{{
    "cause": "A concise explanation of the most likely root cause",
    "files": [
        {{
            "path": "Path of the file that needs to be changed",
            "changes": [
                "Specific change that should be made"
            ]
        }}
    ]
}}"""
    response=generate_response(prompt)
    failure_item=json.loads(response)
    return failure_item