from app.agents.debugger import analyze_test_failure
from app.repository.reader import read_file
from app.repository.editor import write_file
from app.agents.code_generator import generate_code_change
from app.repository.validator import validate_code_change
from app.core.test_runner import run_tests
from app.core.change_tracker import track_change

def repair_failed_implementation(task: str,repository_path: str,implementation: dict,test_result: dict) -> dict:
    debug_info=analyze_test_failure(task=task,implementation=implementation,test_result=test_result)
    results=[]
    changes=[]
    for file in debug_info["files"]:
        content = read_file(f"{repository_path}/{file['path']}")
        response=generate_code_change(task=task,
                                      file_path=file["path"],
                                      current_content=content,
                                      requested_changes=file["changes"]
                                      )
        
        validation=validate_code_change(content,response)
        
        if validation["valid"]==True:
            change=track_change(file_path=file["path"],original_content=content,new_content=response)
            changes.append(change)
            result=write_file(repository_path,file["path"],response)
            results.append(result)
        else:
            results.append(validation)
    new_test_result=run_tests(repository_path)
    return {
    "debug_info": debug_info,
    "changes": changes,
    "test_result": new_test_result
    }

