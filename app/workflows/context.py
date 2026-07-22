from __future__ import annotations

from typing import Any


class ContextBuilder:
    """
    Builds a complete execution context for a workflow.

    Eventually this builder will combine:

    - Organization settings
    - User information
    - Client knowledge
    - Workflow memory
    - Brand voice
    - AI preferences
    - Feature flags
    """

    async def build(
        self,
        *,
        payload: dict[str, Any],
        engine_context: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Build the workflow context.

        Right now this simply merges the incoming payload
        with the engine context.

        Future versions will enrich this with memory,
        knowledge, organization settings, etc.
        """

        context = {
            **engine_context,
            "payload": payload,
        }

        return context