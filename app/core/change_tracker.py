from app.core.diff_generator import generate_diff

def track_change(file_path:str,original_content:str,new_content:str)->dict:
    if original_content==new_content:
        changed=False
    else:
        changed=True

    diff = generate_diff(original_content, new_content)

    return {
        "file_path": file_path,
        "original_content": original_content,
        "new_content": new_content,
        "changed": changed,
        "diff": diff
    }