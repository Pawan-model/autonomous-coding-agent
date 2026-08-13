import subprocess
import sys


def run_tests(repository_path: str) -> dict:

    result=subprocess.run([sys.executable,"-m","pytest"],capture_output=True,text=True,cwd=repository_path)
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
