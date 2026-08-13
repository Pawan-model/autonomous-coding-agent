import os
def file_scan(path:str)->list:
    scanned_files=[]
    supported_scanned_files=[]
    ignore_dirs={".git",".venv","__pycache__"}
    for root,dirs,files in os.walk(path):
        dirs[:]=[directory for directory in dirs
                 if directory not in ignore_dirs]

        for file in files :
            file_path=os.path.join(root,file)
            scanned_files.append(file_path)
    for file_path in scanned_files:
        if is_supported_file(file_path)==True:
            supported_scanned_files.append(file_path)
    return supported_scanned_files
    

def get_file_metadata(file_path: str) -> dict:
    name=os.path.basename(file_path)
    _,extension=os.path.splitext(file_path)
    size=os.path.getsize(file_path)
    return {
        "path":file_path,
        "name":name,
        "extension":extension,
        "size":size
    }

def scan_repository(path: str) -> list:
    file_metadata=[]
    file_paths=file_scan(path)

    for file_path in file_paths:
        data=get_file_metadata(file_path=file_path)
        file_metadata.append(data)

    return file_metadata

def is_supported_file(file_path: str) -> bool:
    supported_extension=['.py','.js','.ts','.jsx',".tsx",".java",".cpp",".c",".h",'.hpp',".go",".rs",".rb",".php",".cs",".md",".json",".yaml",".yml",".toml",".txt"]
    _,extension=os.path.splitext(file_path)
    if extension in supported_extension:
        return True
    else:
        return False


def get_repository_tree(path: str) -> str:
    tree = []

    ignore_dirs = {".git", ".venv", "__pycache__"}

    for root, dirs, files in os.walk(path):
        dirs[:] = [directory for directory in dirs
                   if directory not in ignore_dirs]

        relative_root = os.path.relpath(root, path)

        if relative_root == ".":
            depth = 0
        else:
            depth = relative_root.count(os.sep) + 1

        for directory in dirs:
            tree.append("    " * depth + directory + "/")

        for file in files:
            if is_supported_file(file):
                tree.append("    " * (depth + 1) + file)

    return "\n".join(tree)

