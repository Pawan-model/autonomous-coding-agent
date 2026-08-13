from .scanner import file_scan


def read_file(file_path:str)->str:
    with open(file_path,"r") as file:
        content=file.read()
    return content


def search_code(path: str, query: str) -> list:
    file_paths=file_scan(path=path)
    results=[]
    for file_path in file_paths:
        content=read_file(file_path)
        lines=content.splitlines()

        for line_number,line in enumerate(lines,start=1):
            if query.lower() in line.lower():
                results.append({
                    "file_path":file_path,
                    "line_number":line_number,
                    "content":line
                })
    return results
            

