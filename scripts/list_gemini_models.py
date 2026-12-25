"""Day 8: list the Gemini models your key can use. python -m scripts.list_gemini_models
Copy one name into GEMINI_MODEL in .env if the default model gives a 404.
"""
import os 

from app import config  # noqa F401 (importing it loads your .env file)
from google import genai

key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if not key:
    raise SystemExit("GEMINI_API_KEY is empty. Add it to .env first.")

client = genai.Client(api_key= key)
for model in client.models.list():
    if "genearteContent" in (model.supported_actions or ()):
        print(model.name.removeprefix("models/")) 