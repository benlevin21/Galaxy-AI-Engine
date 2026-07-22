import json
from typing import Any, Dict, Optional

from app.ai.engine import generate
from app.ai.prompts.loader import load
from app.knowledge.loader import load_client
from app.models.seo import (
    FAQItem,
    SEOArticlePackageResponse,
    SEOArticleRequest,
)


def parse_faq_json(faq_text: str) -> list:
    """
    Extract and parse a JSON array from the AI response.
    Handles Markdown code fences and surrounding commentary.
    """

    cleaned_text = faq_text.strip()

    # Remove common Markdown code fences.
    if cleaned_text.startswith("```json"):
        cleaned_text = cleaned_text[len("```json"):].strip()
    elif cleaned_text.startswith("```"):
        cleaned_text = cleaned_text[len("```"):].strip()

    if cleaned_text.endswith("```"):
        cleaned_text = cleaned_text[:-3].strip()

    # Extract the JSON array if extra text surrounds it.
    array_start = cleaned_text.find("[")
    array_end = cleaned_text.rfind("]")

    if array_start == -1 or array_end == -1:
        raise ValueError(
            "The FAQ response did not contain a JSON array."
        )

    json_text = cleaned_text[array_start:array_end + 1]

    return json.loads(json_text)


def build_faq_schema(faq_items: list) -> str:
    """
    Build valid FAQPage JSON-LD from validated FAQ items.
    """

    schema_data = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item.question,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": item.answer,
                },
            }
            for item in faq_items
        ],
    }

    schema_json = json.dumps(
        schema_data,
        ensure_ascii=False,
        indent=2,
    )

    return (
        '<script type="application/ld+json">\n'
        f"{schema_json}\n"
        "</script>"
    )

def _resolve_location(client_data: Dict[str, Any]) -> Optional[str]:
    """
    Resolve a useful default location from different client profile formats.
    """

    primary_location = client_data.get("primary_location")

    if primary_location:
        return str(primary_location)

    primary_locations = client_data.get("primary_locations")

    if isinstance(primary_locations, list) and primary_locations:
        return ", ".join(str(location) for location in primary_locations)

    default_seo = client_data.get("default_seo", {})

    if isinstance(default_seo, dict):
        primary_market = default_seo.get("primary_market")

        if primary_market:
            return str(primary_market)

    return None

def _format_knowledge(value: Any) -> str:
    """
    Convert client knowledge into readable prompt text.

    Supports strings, lists, and nested dictionaries.
    """

    if value is None:
        return "Not provided"

    if isinstance(value, str):
        return value

    if isinstance(value, list):
        if not value:
            return "Not provided"

        return "\n".join(
            f"- {_format_knowledge(item)}"
            for item in value
        )

    if isinstance(value, dict):
        if not value:
            return "Not provided"

        sections = []

        for key, item in value.items():
            readable_key = key.replace("_", " ").title()
            formatted_item = _format_knowledge(item)

            sections.append(
                f"{readable_key}:\n{formatted_item}"
            )

        return "\n\n".join(sections)

    return str(value)



def _resolve_client_context(
    request: SEOArticleRequest,
) -> Dict[str, Any]:
    """
    Merge explicit request values with saved client knowledge.
    Request values take precedence over client profile values.
    """

    client_data: Dict[str, Any] = {}

    if request.client_id:
        client_data = load_client(request.client_id)

    default_seo = client_data.get("default_seo", {})

    if not isinstance(default_seo, dict):
        default_seo = {}

    brand_voice = client_data.get("brand_voice", {})

    if not isinstance(brand_voice, dict):
        brand_voice = {}

    profile_tone = brand_voice.get("tone")

    if isinstance(profile_tone, list):
        profile_tone = ", ".join(str(item) for item in profile_tone)

    business_name = (
        request.business_name
        or client_data.get("business_name")
    )

    industry = (
        request.industry
        or client_data.get("industry")
    )

    location = (
        request.location
        or _resolve_location(client_data)
    )

    target_word_count = (
        request.target_word_count
        or default_seo.get("preferred_word_count")
        or 1500
    )

    tone = (
        request.tone
        or default_seo.get("default_tone")
        or profile_tone
        or "professional"
    )

    if not business_name:
        raise ValueError(
            "business_name is required when no valid client profile supplies it."
        )

    if not industry:
        raise ValueError(
            "industry is required when no valid client profile supplies it."
        )

    if not location:
        raise ValueError(
            "location is required when no valid client profile supplies it."
        )

    return {
        "client_data": client_data,
        "business_name": business_name,
        "industry": industry,
        "location": location,
        "target_word_count": target_word_count,
        "tone": tone,
    }

def generate_seo_package(
    request: SEOArticleRequest,
) -> SEOArticlePackageResponse:
    """
    Generate a complete SEO content package.
    """

    client_context = _resolve_client_context(request)
    client_data = client_context["client_data"]

    base_variables = {
        "business_name": client_context["business_name"],
        "industry": client_context["industry"],
        "location": client_context["location"],
        "primary_keyword": request.primary_keyword,
        "secondary_keywords": ", ".join(request.secondary_keywords),
        "target_word_count": client_context["target_word_count"],
        "tone": client_context["tone"],

        "approved_facts": _format_knowledge(
            client_data.get("approved_facts")
        ),
        "company_details": _format_knowledge(
            client_data.get("company_details")
        ),
        "services": _format_knowledge(
            client_data.get("services")
        ),
        "target_audiences": _format_knowledge(
            client_data.get("target_audiences")
        ),
        "service_areas": _format_knowledge(
            client_data.get("service_areas")
        ),
        "brand_voice": _format_knowledge(
            client_data.get("brand_voice")
        ),
        "preferred_terms": _format_knowledge(
            client_data.get("preferred_terms")
        ),
        "avoid_terms": _format_knowledge(
            client_data.get("avoid_terms")
        ),
        "content_rules": _format_knowledge(
            client_data.get("content_rules")
        ),
    }

    # 1. Generate the article outline.
    outline_prompt = load(
        "seo",
        "outline",
        base_variables,
    )
    outline = generate(outline_prompt).strip()

    # 2. Generate the article using the approved outline.
    article_variables = {
        **base_variables,
        "outline": outline,
    }

    article_prompt = load(
        "seo",
        "article",
        article_variables,
    )
    article = generate(article_prompt).strip()

    # The remaining assets use the finished article.
    content_variables = {
        **base_variables,
        "article": article,
    }

    # 3. Generate the title.
    title_prompt = load(
        "seo",
        "title",
        content_variables,
    )
    title = generate(title_prompt).strip()

    # 4. Generate the meta description.
    meta_prompt = load(
        "seo",
        "meta",
        content_variables,
    )
    meta_description = generate(meta_prompt).strip()

    # 5. Generate the slug.
    slug_prompt = load(
        "seo",
        "slug",
        content_variables,
    )
    slug = generate(slug_prompt).strip()

    # 6. Generate and parse FAQs.
    faq_prompt = load(
        "seo",
        "faq",
        content_variables,
    )
    faq_text = generate(faq_prompt).strip()

    try:
        faq_data = parse_faq_json(faq_text)
        faq_items = [FAQItem(**item) for item in faq_data]

    except (json.JSONDecodeError, TypeError, KeyError, ValueError) as exc:
        print("RAW FAQ RESPONSE:")
        print(repr(faq_text))

        raise ValueError(
            "The AI returned invalid FAQ JSON."
        ) from exc

    # 7. Build FAQ schema deterministically.


    faq_schema = build_faq_schema(faq_items)
    # 8. Generate social media copy.
    social_prompt = load(
        "seo",
        "social",
        content_variables,
    )
    social_post = generate(social_prompt).strip()

    # 9. Generate a Google Business Profile post.
    gbp_prompt = load(
        "seo",
        "gbp",
        content_variables,
    )
    gbp_post = generate(gbp_prompt).strip()

    # 10. Generate the featured-image prompt.
    image_prompt_template = load(
        "seo",
        "image",
        content_variables,
    )
    image_prompt = generate(image_prompt_template).strip()

    return SEOArticlePackageResponse(
        outline=outline,
        title=title,
        meta_description=meta_description,
        slug=slug,
        article=article,
        faq=faq_items,
        faq_schema=faq_schema,
        social_post=social_post,
        gbp_post=gbp_post,
        image_prompt=image_prompt,
    )