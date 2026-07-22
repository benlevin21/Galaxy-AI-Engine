from __future__ import annotations

from dataclasses import dataclass

from app.bootstrap.workflows import create_workflow_registry
from app.config import Settings, get_settings
from app.workflows.engine import WorkflowEngine
from app.workflows.registry import WorkflowRegistry
from app.workflows.runner import WorkflowRunner


@dataclass
class GalaxyApplication:
    """
    Container for Galaxy AI application services.

    This gives FastAPI and future services one centralized place
    to access shared runtime components.
    """

    settings: Settings
    workflow_registry: WorkflowRegistry
    workflow_runner: WorkflowRunner
    workflow_engine: WorkflowEngine


def create_application() -> GalaxyApplication:
    """
    Build and return the Galaxy AI application runtime.
    """

    settings = get_settings()

    workflow_registry = create_workflow_registry()

    workflow_runner = WorkflowRunner()

    workflow_engine = WorkflowEngine(
        registry=workflow_registry,
    )

    return GalaxyApplication(
        settings=settings,
        workflow_registry=workflow_registry,
        workflow_runner=workflow_runner,
        workflow_engine=workflow_engine,
    )