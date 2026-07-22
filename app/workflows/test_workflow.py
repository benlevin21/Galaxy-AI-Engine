from __future__ import annotations

from typing import Any

from app.workflows.base import BaseWorkflow


class TestWorkflow(BaseWorkflow):
    """Simple workflow used to verify the Galaxy workflow runtime."""

    name = "test"

    async def execute(
        self,
        payload: dict[str, Any],
        context: dict[str, Any],
    ) -> dict[str, Any]:
        return {
            "success": True,
            "message": "Galaxy Workflow Engine is operational.",
            "payload": payload,
            "context": context,
        }