def validate_code_change(original_content:str,new_content:str)->dict:
    if not new_content or original_content == new_content:
        return {"valid":False,
                "reason":"generated content either unchanged or empty"}
    
    return {"valid":True,
                "reason":"code change is valid"}