from app.repository.scanner import (
    scan_repository,
    get_repository_tree,
)
from app.repository.reader import (
    search_code,
    read_file,
)

def scan_repository_tool(path: str):
    return scan_repository(path)


def get_repository_tree_tool(path: str):
    return get_repository_tree(path)


def search_code_tool(path: str, query: str):
    return search_code(path, query)


def read_file_tool(file_path: str):
    return read_file(file_path)