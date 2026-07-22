from app.ai.providers.provider_factory import get_provider


def generate(prompt: str) -> str:

    provider = get_provider()

    return provider.generate(prompt) 