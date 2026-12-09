import os

from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
MAX_TOOL_ITERATIONS = 5  # защита от бесконечного цикла
