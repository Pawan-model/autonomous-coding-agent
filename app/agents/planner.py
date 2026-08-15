from app.agents.llm import generate_response
import json


def create_plan(task: str, repository_context: str) -> dict:
    prompt=f"""You are the planning component of an autonomous coding agent.

Your job is to analyze a user's coding task and the provided repository context, then create a precise implementation plan.

USER TASK:
{task}

REPOSITORY CONTEXT:
{repository_context}

Requirements:
1. Understand the user's actual objective.
2. Identify which parts of the repository are likely relevant.
3. Break the task into concrete, ordered implementation steps.
4. Include necessary investigation steps before making changes.
5. Do not write code.
6. Do not invent files, functions, or repository details that are not supported by the provided context.
7. Return ONLY valid JSON.

Return exactly this structure:

{{
  "goal": "A concise description of the overall objective",
  "steps": [
    "Step 1",
    "Step 2",
    "Step 3"
  ]
}}""" 

    response=generate_response(prompt)
    plan=json.loads(response)
    return plan
    
