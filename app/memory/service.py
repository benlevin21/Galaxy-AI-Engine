from datetime import datetime

from app.memory.models import WorkflowRun, WorkflowRunCreate
from app.memory.repository import (
    get_workflow_run,
    initialize_database,
    list_workflow_runs,
    save_workflow_run,
    update_workflow_run,
)


initialize_database()


def start_run(request: WorkflowRunCreate) -> WorkflowRun:
    """
    Create a new workflow execution record.
    """

    run = WorkflowRun(
        client_id=request.client_id,
        workflow=request.workflow,
        inputs=request.inputs,
        provider=request.provider,
        model=request.model,
        status="running",
    )

    return save_workflow_run(run)


def complete_run(
    run: WorkflowRun,
    outputs: dict,
) -> WorkflowRun:
    """
    Mark a workflow as completed.
    """

    run.status = "completed"
    run.outputs = outputs
    run.completed_at = datetime.utcnow()

    return update_workflow_run(run)


def fail_run(
    run: WorkflowRun,
    error: str,
) -> WorkflowRun:
    """
    Mark a workflow as failed.
    """

    run.status = "failed"
    run.error_message = error
    run.completed_at = datetime.utcnow()

    return update_workflow_run(run)


def get_run(run_id: str):
    return get_workflow_run(run_id)


def list_runs(client_id=None, limit=50):
    return list_workflow_runs(
        client_id=client_id,
        limit=limit,
    )