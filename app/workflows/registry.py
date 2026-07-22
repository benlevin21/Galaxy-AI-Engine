from __future__ import annotations

from typing import Any, Protocol


class Workflow(Protocol):
    """
    Protocol every workflow must implement.
    """

    name: str

    async def run(
        self,
        payload: dict[str, Any],
        context: dict[str, Any],
    ) -> dict[str, Any]:
        ...


class WorkflowRegistry:
    """
    Stores every workflow available to the Galaxy AI runtime.

    The registry is responsible only for registering and retrieving
    workflow objects. It does not execute them.

    Example:

        registry.register(SEOPackageWorkflow())

        workflow = registry.get("seo_package")
    """

    def __init__(self) -> None:
        self._workflows: dict[str, Workflow] = {}

    def register(self, workflow: Workflow) -> None:
        """
        Register a workflow instance.
        """

        if workflow.name in self._workflows:
            raise ValueError(
                f"Workflow '{workflow.name}' is already registered."
            )

        self._workflows[workflow.name] = workflow

    def unregister(self, workflow_name: str) -> None:
        """
        Remove a workflow.
        """

        self._workflows.pop(workflow_name, None)

    def get(self, workflow_name: str) -> Workflow | None:
        """
        Return a workflow if it exists.
        """

        return self._workflows.get(workflow_name)

    def exists(self, workflow_name: str) -> bool:
        """
        Check if a workflow exists.
        """

        return workflow_name in self._workflows

    def list(self) -> list[str]:
        """
        Return registered workflow names.
        """

        return sorted(self._workflows.keys())

    def clear(self) -> None:
        """
        Remove all registered workflows.
        """

        self._workflows.clear()

    def __len__(self) -> int:
        return len(self._workflows)

    def __contains__(self, workflow_name: str) -> bool:
        return workflow_name in self._workflows