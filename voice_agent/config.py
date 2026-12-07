"""Settings loaded from environment variables / .env file."""
import os

from dotenv import load_dotenv

load_dotenv()

# Any OpenAI-compatible API works. Default: Groq (free tier, fast Whisper + Llama).
API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL", "https://api.groq.com/openai/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
STT_MODEL = os.getenv("STT_MODEL", "whisper-large-v3-turbo")

LANGUAGE = os.getenv("LANGUAGE", "de")
SAMPLE_RATE = 16_000
NOTES_FILE = os.getenv("NOTES_FILE", "notes.json")
