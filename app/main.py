from fastapi import FastAPI

from app.bootstrap import create_application

from app.routes.health import router as health_router
from app.routes.chat import router as chat_router
from app.routes.seo import router as seo_router
from app.routes.gbp import router as gbp_router
from app.routes.audit import router as audit_router
from app.routes.workflows import router as workflows_router


# Build the Galaxy application runtime
galaxy = create_application()


# FastAPI application
app = FastAPI(
    title=galaxy.settings.app_name,
    description="AI Engine for Galaxy Marketing Services",
    version="0.1.0",
    debug=galaxy.settings.debug,
)

# Make the shared Galaxy runtime available inside routes
app.state.galaxy = galaxy


@app.get("/", tags=["System"])
def root():
    return {
        "service": galaxy.settings.app_name,
        "version": "0.1.0",
        "status": "running",
        "environment": galaxy.settings.environment,
    }


# Routes
app.include_router(workflows_router)
app.include_router(health_router)
app.include_router(chat_router)
app.include_router(seo_router)
app.include_router(gbp_router)
app.include_router(audit_router)
app.include_router(audit_router)