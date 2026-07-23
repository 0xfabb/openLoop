import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
apiKey = os.environ.get("OPENAI_KEY")

client = OpenAI(api_key=apiKey)
