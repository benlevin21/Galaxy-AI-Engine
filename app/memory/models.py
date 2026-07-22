from datetime import datetime
from typing import Any, Dict, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class WorkflowRunCreate(BaseModel):
    """
    Data required when a workflow run begins.
    """

    client_id: Optional[str] = None
    workflow: str
    inputs: Dict[str, Any] = Field(default_factory=dict)
    provider: Optional[str] = None
    model: Optional[str] = None


class WorkflowRun(BaseModel):
    """
    Persistent record of a Galaxy AI workflow execution.
    """

    run_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    client_id: Optional[str] = None
    workflow: str
    status: str = "pending"

    inputs: Dict[str, Any] = Field(default_factory=dict)
    outputs: Dict[str, Any] = Field(default_factory=dict)

    provider: Optional[str] = None
    model: Optional[str] = None
    error_message: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None