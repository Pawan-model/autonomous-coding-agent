from google.genai import types
from app.agents.tools import repository_tools, available_tools
from app.agents.llm import client
from app.agents.planner import create_plan
from app.agents.coder import generate_implementation
from app.agents.implementer import implement_changes
from app.agents.repair import repair_failed_implementation
from app.core.rollback import rollback_changes


def ask_agent(user_request: str,repository_path:str):
    contents=user_request
    repository_results=[]
    repair_attempts = 0
    repairing=None
    while True:
        response=client.models.generate_content(
            model="gemini-3.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                tools=[repository_tools]
            )
        )
        if not response.function_calls:
            repository_context="\n\n".join(str(results) for results in repository_results)
            plan=create_plan(user_request,repository_context=repository_context)
            implementation=generate_implementation(user_request,repository_context,plan)
            results,test_result,changes=implement_changes(task=user_request,
                                      repository_path=repository_path,
                                      implementation=implementation)
            while not test_result["success"] and repair_attempts<3:
                
                repairing=repair_failed_implementation(task=user_request,
                                                       repository_path=repository_path,
                                                       implementation=implementation,
                                                       test_result=test_result)
                changes.extend(repairing["changes"])
                test_result=repairing["test_result"]
                repair_attempts+=1
            rollback_result=None
            if not test_result["success"] and repair_attempts >= 3:
                rollback_result = rollback_changes(
                    repository_path=repository_path,
                    changes=changes
                    )
            return {
                    "implementation": implementation,
                    "plan": plan,
                    "results": results,
                    "changes":changes,
                    "repair": repairing if repair_attempts > 0 else None,
                    "test_result": test_result,
                    "rollback_result": rollback_result
                }
            
        function_call=response.function_calls[0]
        name=function_call.name
        args=function_call.args
        tool=available_tools.get(name)
        result=tool(**args)
        repository_results.append(result)
        function_response=types.Part.from_function_response(name=name,response={"result":result})
        contents = [
        user_request,
        response.candidates[0].content,
        types.Content(
            role="user",
            parts=[function_response]
        )]


result = ask_agent(
    "Modify the file_scan function so that it returns an incorrect result intentionally, then make the tests fail.",
    "."
)
print(result)