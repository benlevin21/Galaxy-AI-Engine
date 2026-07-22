from __future__ import annotations

from app.workflows.registry import WorkflowRegistry
from app.workflows.test_workflow import TestWorkflow


def create_workflow_registry() -> WorkflowRegistry:
    """
    Create and populate the Galaxy AI workflow registry.

    Add each new workflow here as it is introduced.
    """

    registry = WorkflowRegistry()

    registry.register(TestWorkflow())

    return registry