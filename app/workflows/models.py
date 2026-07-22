from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class WorkflowMetadata(BaseModel):
    """
    Metadata supplied by the Workflow Engine.
    """

    run_id: str
    workflow_name: str

    organization_id: str | None = None
    client_id: str | None = None
    user_id: str | None = None

    started_at: datetime


class WorkflowRequest(BaseModel):
    """
    The original request sent into a workflow.
    """

    payload: dict[str, Any] = Field(default_factory=dict)


class WorkflowContext(BaseModel):
    """
    The fully-built context supplied to a workflow.

    Future versions will include memory, knowledge,
    AI preferences, organization settings, etc.
    """

    metadata: WorkflowMetadata

    payload: dict[str, Any] = Field(default_factory=dict)

    knowledge: dict[str, Any] = Field(default_factory=dict)

    memory: dict[str, Any] = Field(default_factory=dict)

    organization: dict[str, Any] = Field(default_factory=dict)

    ai: dict[str, Any] = Field(default_factory=dict)


class WorkflowResult(BaseModel):
    """
    Standardized workflow response.
    """

    success: bool = True

    data: dict[str, Any] = Field(default_factory=dict)

    message: str | None = None

    warnings: list[str] = Field(default_factory=list)

    metrics: dict[str, Any] = Field(default_factory=dict)