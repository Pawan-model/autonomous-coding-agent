from app.repository.editor import write_file

def rollback_changes(repository_path: str, changes: list) -> list:
    results=[]
    for change in reversed(changes):
        result=write_file(repository_path,file_path=change["file_path"],content=change["original_content"])
        results.append(result)
    return results