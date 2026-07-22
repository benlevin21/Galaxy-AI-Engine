from app.ai.providers.base import AIProvider


class OllamaProvider(AIProvider):

    def generate(self, prompt: str) -> str:
        raise NotImplementedError("Ollama provider not implemented yet.")