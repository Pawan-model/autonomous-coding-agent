import subprocess

def run_git_command(repository_path: str, command: list) -> dict:
    result=subprocess.run(command,capture_output=True,text=True,cwd=repository_path)
    stdout=result.stdout
    stderr=result.stderr
    return_code=result.returncode
    if result.returncode==0:
            return {
                "success":True,
                "return_code":return_code,
                "stdout":stdout,
                "stderr":stderr,
            }
    else:
        return {
                "success":False,
                "return_code":return_code,
                "stdout":stdout,
                "stderr":stderr,
            }

def get_git_status(repository_path: str) -> dict:
     result = run_git_command(
    repository_path,
    ["git", "status", "--short"]
        )
     return result

def get_git_diff(repository_path: str) -> dict:
    result = run_git_command(
        repository_path,
        ["git", "diff"]
    )

    return result

def git_commit(repository_path: str, file_paths: list, message: str) -> dict:
     add_command=["git","add",*file_paths]

     add_result= run_git_command(repository_path,add_command)

     if not add_result["success"]:
          return {
            "success": False,
            "stage_result": add_result,
            "commit_result": None
        }

     git_command=["git","commit","-m",message]
     commit_result=run_git_command(repository_path,git_command)

     return {
        "success": commit_result["success"],
        "stage_result": add_result,
        "commit_result": commit_result
    }

def get_git_log(repository_path: str) -> dict:
    return run_git_command(
        repository_path,
        ["git", "log", "--oneline", "-5"]
    )

