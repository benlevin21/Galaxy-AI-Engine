from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseWorkflow(ABC):
    """
    Base class for every Galaxy AI workflow.

    Every workflow follows the same lifecycle:

        validate_input()
            ↓
        build_context()
            ↓
        execute()
            ↓
        validate_output()
            ↓
        return result
    """

    name: str = "base"

    async def run(
        self,
        payload: dict[str, Any],
        context: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Standard workflow lifecycle.
        """

        self.validate_input(payload)

        workflow_context = await self.build_context(
            payload=payload,
            context=context,
        )

        result = await self.execute(
            payload=payload,
            context=workflow_context,
        )

        self.validate_output(result)

        return result

    def validate_input(
        self,
        payload: dict[str, Any],
    ) -> None:
        """
        Override if a workflow requires validation.
        """

        return

    async def build_context(
        self,
        payload: dict[str, Any],
        context: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Override to load memory, knowledge, etc.

        Default behavior simply returns the engine context.
        """

        return context

    @abstractmethod
    async def execute(
        self,
        payload: dict[str, Any],
        context: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Every workflow must implement its own execution logic.
        """

        raise NotImplementedError

    def validate_output(
        self,
        result: dict[str, Any],
    ) -> None:
        """
        Override for output validation.
        """

        return