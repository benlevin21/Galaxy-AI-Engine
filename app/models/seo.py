from typing import List, Optional

from pydantic import BaseModel, Field


class SEOArticleRequest(BaseModel):
    client_id: Optional[str] = None

    business_name: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None

    primary_keyword: str
    secondary_keywords: List[str] = Field(default_factory=list)

    target_word_count: Optional[int] = None
    tone: Optional[str] = None


class FAQItem(BaseModel):
    question: str
    answer: str


class SEOArticlePackageResponse(BaseModel):
    outline: str
    title: str
    meta_description: str
    slug: str
    article: str
    faq: List[FAQItem]
    faq_schema: str
    social_post: str
    gbp_post: str
    image_prompt: str