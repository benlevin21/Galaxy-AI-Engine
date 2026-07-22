from app.ai.engine import generate
from app.ai.prompts.loader import load


def generate_article(request) -> str:

    prompt = load(
        "seo",
        "article",
        {
            "business_name": request.business_name,
            "industry": request.industry,
            "location": request.location,
            "primary_keyword": request.primary_keyword,
            "secondary_keywords": ", ".join(request.secondary_keywords),
            "target_word_count": request.target_word_count,
            "tone": request.tone,
        },
    )

    return generate(prompt)