import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import time

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(
        timeout=30000
    )
)

def generate_response(prompt:str)->str:
    time.sleep(10)
    content=client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    result=content.text
    return result

