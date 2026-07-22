from fastapi import APIRouter

from app.memory.models import WorkflowRunCreate
from app.memory.service import (
    complete_run,
    fail_run,
    start_run,
)
from app.models.seo import (
    SEOArticlePackageResponse,
    SEOArticleRequest,
)
from app.services.seo_pipeline import generate_seo_package
from app.services.seo_service import generate_article


router = APIRouter(
    prefix="/seo",
    tags=["SEO"],
)


@router.post("/article")
def create_article(request: SEOArticleRequest):
    article = generate_article(request)

    return {
        "article": article,
    }


@router.post(
    "/generate",
    response_model=SEOArticlePackageResponse,
)
def create_seo_package(
    request: SEOArticleRequest,
) -> SEOArticlePackageResponse:
    run = start_run(
        WorkflowRunCreate(
            client_id=request.client_id,
            workflow="seo_package",
            inputs=request.model_dump(mode="json"),
            provider="openai",
            model="configured-model",
        )
    )

    try:
        package = generate_seo_package(request)

        complete_run(
            run,
            outputs=package.model_dump(mode="json"),
        )

        return package

    except Exception as exc:
        fail_run(
            run,
            error=str(exc),
        )

        raise