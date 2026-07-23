import os
from google import genai
from dotenv import load_dotenv

load_dotenv("../.env")
apiKey = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=apiKey)
