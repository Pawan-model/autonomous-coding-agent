import json


def save_state(state, file_path: str):
    with open(file_path, "w") as file:
        json.dump(state.__dict__, file, indent=4)


def load_state(file_path: str):
    with open(file_path, "r") as file:
        return json.load(file)

def summarize_previous_state(previous_state: dict) -> dict:
    return {
        "user_request": previous_state.get("user_request"),
        "plan": previous_state.get("plan"),
        "test_result": previous_state.get("test_result"),
        "repair_attempts": previous_state.get("repair_attempts"),
        "rollback_result": previous_state.get("rollback_result"),
        "commit_result": previous_state.get("commit_result"),
    }