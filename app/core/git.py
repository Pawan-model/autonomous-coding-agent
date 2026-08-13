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

print(get_git_diff("."))