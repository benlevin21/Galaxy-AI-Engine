from pathlib import Path
import os

from dotenv import load_dotenv
from openai import OpenAI

from app.ai.providers.base import AIProvider


env_path = Path(__file__).resolve().parents[3] / ".env"
load_dotenv(env_path)


class OpenAIProvider(AIProvider):

    def __init__(self):

        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        )

    def generate(self, prompt: str) -> str:

        response = self.client.responses.create(
            model="gpt-5",
            input=prompt,
        )

        return response.output_text