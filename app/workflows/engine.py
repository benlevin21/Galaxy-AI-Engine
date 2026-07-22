from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from app.workflows.registry import WorkflowRegistry


logger = logging.getLogger(__name__)


class WorkflowNotFoundError(Exception):
    """Raised when a requested workflow is not registered."""


class WorkflowExecutionError(Exception):
    """Raised when a workflow fails during execution."""


class WorkflowEngine:
    """
    Central execution engine for Galaxy AI workflows.

    Responsibilities:
    - Locate workflows through the workflow registry
    - Create a unique workflow run ID
    - Execute the selected workflow
    - Return a consistent response structure
    - Log successful and failed executions

    Memory persistence, context building, and AI routing can be injected
    into individual workflows or added to this engine as the platform grows.
    """

    def __init__(self, registry: WorkflowRegistry) -> None:
        self.registry = registry

    async def run(
        self,
        workflow_name: str,
        payload: dict[str, Any],
        *,
        organization_id: str | None = None,
        client_id: str | None = None,
        user_id: str | None = None,
    ) -> dict[str, Any]:
        """
        Execute a registered workflow.

        Args:
            workflow_name:
                Registry name of the workflow, such as ``seo_package``.

            payload:
                Input data required by the workflow.

            organization_id:
                Optional organization identifier for future multi-tenant support.

            client_id:
                Optional client identifier used for knowledge and memory lookup.

            user_id:
                Optional authenticated user identifier.

        Returns:
            A standardized workflow result dictionary.

        Raises:
            WorkflowNotFoundError:
                If the workflow is not registered.

            WorkflowExecutionError:
                If the workflow fails.
        """

        run_id = str(uuid4())
        started_at = datetime.now(timezone.utc)

        workflow = self.registry.get(workflow_name)

        if workflow is None:
            raise WorkflowNotFoundError(
                f"Workflow '{workflow_name}' is not registered."
            )

        logger.info(
            "Starting workflow '%s' with run ID '%s'.",
            workflow_name,
            run_id,
        )

        execution_context: dict[str, Any] = {
            "run_id": run_id,
            "workflow_name": workflow_name,
            "organization_id": organization_id,
            "client_id": client_id,
            "user_id": user_id,
            "started_at": started_at.isoformat(),
        }

        try:
            result = await workflow.run(
                payload=payload,
                context=execution_context,
            )

            completed_at = datetime.now(timezone.utc)

            logger.info(
                "Completed workflow '%s' with run ID '%s'.",
                workflow_name,
                run_id,
            )

            return {
                "run_id": run_id,
                "workflow": workflow_name,
                "status": "completed",
                "organization_id": organization_id,
                "client_id": client_id,
                "user_id": user_id,
                "started_at": started_at.isoformat(),
                "completed_at": completed_at.isoformat(),
                "result": result,
                "error": None,
            }

        except Exception as exc:
            failed_at = datetime.now(timezone.utc)

            logger.exception(
                "Workflow '%s' failed with run ID '%s'.",
                workflow_name,
                run_id,
            )

            raise WorkflowExecutionError(
                f"Workflow '{workflow_name}' failed: {exc}"
            ) from exc