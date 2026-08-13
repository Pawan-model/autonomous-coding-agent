from app.agents.llm import generate_response
import json

def generate_implementation(task:str,repository_context:str, plan:dict)->dict:
    prompt=f"""You are the implementation-planning component of an autonomous coding agent.

Your job is to convert a user's coding task and an existing implementation plan into a precise implementation specification for the coding agent.

You are NOT allowed to modify files and you must NOT write the actual code.

USER TASK:
{task}

REPOSITORY CONTEXT:
{repository_context}

IMPLEMENTATION PLAN:
{plan}

Your responsibilities:

1. Understand the user's actual coding objective.
2. Analyze the repository context carefully.
3. Analyze the implementation plan.
4. Identify the exact repository files that need to be modified.
5. For every file, explain why it needs to be modified.
6. For every file, describe the specific changes that need to be made.
7. Do not identify files that do not need modification.
8. Do not invent files, functions, classes, or repository details that are not supported by the repository context or implementation plan.
9. Preserve the existing architecture unless the task explicitly requires an architectural change.
10. Prefer the smallest set of changes necessary to correctly implement the task.
11. Consider dependencies between the files and order the changes logically.
12. Do not write source code.
13. Return ONLY valid JSON.
14. Do not wrap the JSON in Markdown code fences.
15. Do not include explanations outside the JSON.

Return exactly this structure:

{{
  "files": [
    {{
      "path": "path/to/file",
      "reason": "Why this file needs to be modified",
      "changes": [
        "Specific change that needs to be made",
        "Another specific change if necessary"
      ]
    }}
  ]
}}"""
    response=generate_response(prompt)
    plan=json.loads(response)
    return plan



