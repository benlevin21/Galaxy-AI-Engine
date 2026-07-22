from pathlib import Path
import os

from dotenv import load_dotenv
from openai import OpenAI

from app.services.prompt_loader import load_prompt

# Load .env
env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_path)

print("Looking for:", env_path)
print("Exists:", env_path.exists())

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

def chat(message: str) -> str:
    """
    General chat endpoint using the SEO article prompt.
    """

    system_prompt = load_prompt("seo", "article")

    full_prompt = f"""
{system_prompt}

User Request:
{message}
"""

    response = client.responses.create(
        model="gpt-5",
        input=full_prompt,
    )

    return response.output_text
