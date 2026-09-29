import os
from dotenv import load_dotenv

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")

if not gemini_api_key:
    raise EnvironmentError(
        "GEMINI_API_KEY is not set. Add it to your .env file"
    )
