from pathlib import Path

def validate_file_path(repository_path:str,file_path:str)->str:
    repository=Path(repository_path).resolve()
    target=(repository/file_path).resolve()
    try:
        target.relative_to(repository)
    except ValueError:
        raise ValueError("file path is outside the repository")

    return str(target)

def write_file(repository_path:str,file_path:str,content:str)->dict:
    validated_path=validate_file_path(repository_path,file_path)

    if not Path(validated_path).is_file():
        raise FileNotFoundError("Target file does not exist")
    
    with open(validated_path ,"w") as file:
        file.write(content)

    return {"file_path": validated_path,
            "status": "updated"}


