from __future__ import annotations

from typing import Any

from app.workflows.base import BaseWorkflow
from app.workflows.context import ContextBuilder


class WorkflowRunner:
    """
    Executes an individual workflow.

    Responsibilities:
        - Build execution context
        - Execute the workflow
        - Return the workflow result

    The runner does NOT:
        - Choose workflows
        - Handle memory persistence
        - Route AI providers
        - Register workflows

    Those responsibilities belong elsewhere.
    """

    def __init__(
        self,
        context_builder: ContextBuilder | None = None,
    ) -> None:
        self.context_builder = context_builder or ContextBuilder()

    async def run(
        self,
        workflow: BaseWorkflow,
        payload: dict[str, Any],
        engine_context: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Execute a workflow.

        Parameters
        ----------
        workflow:
            Workflow instance.

        payload:
            User supplied input.

        engine_context:
            Metadata supplied by the Workflow Engine.

        Returns
        -------
        dict
            Workflow result.
        """

        context = await self.context_builder.build(
            payload=payload,
            engine_context=engine_context,
        )

        result = await workflow.run(
            payload=payload,
            context=context,
        )

        return result