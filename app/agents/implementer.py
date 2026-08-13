from app.repository.reader import read_file
from app.repository.editor import write_file
from app.agents.code_generator import generate_code_change
from app.repository.validator import validate_code_change
from app.core.test_runner import run_tests
from app.core.change_tracker import track_change
from app.agents.reviewer import review_code_change

def implement_changes(task:str,repository_path:str,implementation:dict):
    results=[]
    changes=[]

    for file in implementation["files"]:
        review_attempts=0
        review=None
        file_path=file["path"]
        requested_changes=file["changes"]

        current_content = read_file(
                f"{repository_path}/{file_path}"
                )
        while review_attempts<2:
            generation_changes = requested_changes.copy()

            if review is not None and not review["approved"]:
                generation_changes.append(
                    f"Reviewer feedback: {review['issues']}"
                )
                requested_changes=generation_changes
            new_content=generate_code_change(task=task,
                                            file_path=file_path,
                                            current_content=current_content,
                                            requested_changes=requested_changes)
            review = review_code_change(
                task=task,
                file_path=file_path,
                original_content=current_content,
                new_content=new_content
            )
            review_attempts+=1
            if review["approved"]:
                break

        if review["approved"] == False:
            results.append({
                "file_path": file_path,
                "status": "review_rejected",
                "review": review
            })
            continue
        
        validation=validate_code_change(original_content=current_content,new_content=new_content)
        if validation["valid"]==False:
            results.append(validation)
            continue
        change=track_change(file_path=file_path,
                                    original_content=current_content,
                                    new_content=new_content)
        changes.append(change)

        result=write_file(repository_path=repository_path,
                          file_path=file_path,
                          content=new_content)
        results.append(result)
    test_result=run_tests(repository_path)

    return results,test_result, changes
