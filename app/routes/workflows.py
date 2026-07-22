from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app.workflows.engine import (
    WorkflowExecutionError,
    WorkflowNotFoundError,
)


router = APIRouter(
    prefix="/workflows",
    tags=["Workflows"],
)


class WorkflowRunRequest(BaseModel):
    inputs: dict[str, Any] = Field(default_factory=dict)
    client_id: str | None = None
    organization_id: str | None = None


class WorkflowRunResponse(BaseModel):
    workflow: str
    status: str
    result: dict[str, Any]


@router.get("")
def list_workflows(request: Request) -> dict[str, Any]:
    galaxy = request.app.state.galaxy

    return {
        "registered_workflows": galaxy.workflow_registry.list()
    }


@router.post(
    "/{workflow_name}/run",
    response_model=WorkflowRunResponse,
)
async def run_workflow(
    workflow_name: str,
    body: WorkflowRunRequest,
    request: Request,
) -> WorkflowRunResponse:
    galaxy = request.app.state.galaxy

    try:
        result = await galaxy.workflow_engine.run(
    workflow_name=workflow_name,
    payload=body.inputs,
    organization_id=body.organization_id,
    client_id=body.client_id,
)

    except WorkflowNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except WorkflowExecutionError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc

    return WorkflowRunResponse(
        workflow=workflow_name,
        status="completed",
        result=result,
    )