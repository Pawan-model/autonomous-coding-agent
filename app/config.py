import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    model_name: str
    max_steps: int
    command_timeout: int
    max_retries: int


def _load_settings() -> Settings:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

    return Settings(
        gemini_api_key=api_key,
        model_name=os.getenv("MODEL_NAME", "gemini-4-hydrogen").strip(),
        max_steps=int(os.getenv("MAX_STEPS", "15")),
        command_timeout=int(os.getenv("COMMAND_TIMEOUT", "30")),
        max_retries=int(os.getenv("MAX_RETRIES", "3")),
    )


settings = _load_settings()