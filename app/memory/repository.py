import json
import sqlite3
from pathlib import Path
from typing import List, Optional

from app.memory.models import WorkflowRun


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "storage" / "database" / "galaxy_ai.db"


def _get_connection() -> sqlite3.Connection:
    """
    Create a SQLite connection configured to return dictionary-like rows.
    """

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database() -> None:
    """
    Create the workflow_runs table if it does not already exist.
    """

    with _get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS workflow_runs (
                run_id TEXT PRIMARY KEY,
                client_id TEXT,
                workflow TEXT NOT NULL,
                status TEXT NOT NULL,
                inputs TEXT NOT NULL,
                outputs TEXT NOT NULL,
                provider TEXT,
                model TEXT,
                error_message TEXT,
                created_at TEXT NOT NULL,
                completed_at TEXT
            )
            """
        )

        connection.commit()


def save_workflow_run(run: WorkflowRun) -> WorkflowRun:
    """
    Insert a new workflow run into SQLite.
    """

    with _get_connection() as connection:
        connection.execute(
            """
            INSERT INTO workflow_runs (
                run_id,
                client_id,
                workflow,
                status,
                inputs,
                outputs,
                provider,
                model,
                error_message,
                created_at,
                completed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run.run_id,
                run.client_id,
                run.workflow,
                run.status,
                json.dumps(
                    run.inputs,
                    ensure_ascii=False,
                ),
                json.dumps(
                    run.outputs,
                    ensure_ascii=False,
                ),
                run.provider,
                run.model,
                run.error_message,
                run.created_at.isoformat(),
                (
                    run.completed_at.isoformat()
                    if run.completed_at
                    else None
                ),
            ),
        )

        connection.commit()

    return run


def update_workflow_run(run: WorkflowRun) -> WorkflowRun:
    """
    Update an existing workflow run.
    """

    with _get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE workflow_runs
            SET
                client_id = ?,
                workflow = ?,
                status = ?,
                inputs = ?,
                outputs = ?,
                provider = ?,
                model = ?,
                error_message = ?,
                created_at = ?,
                completed_at = ?
            WHERE run_id = ?
            """,
            (
                run.client_id,
                run.workflow,
                run.status,
                json.dumps(
                    run.inputs,
                    ensure_ascii=False,
                ),
                json.dumps(
                    run.outputs,
                    ensure_ascii=False,
                ),
                run.provider,
                run.model,
                run.error_message,
                run.created_at.isoformat(),
                (
                    run.completed_at.isoformat()
                    if run.completed_at
                    else None
                ),
                run.run_id,
            ),
        )

        if cursor.rowcount == 0:
            raise ValueError(
                f"Workflow run not found: {run.run_id}"
            )

        connection.commit()

    return run


def get_workflow_run(
    run_id: str,
) -> Optional[WorkflowRun]:
    """
    Retrieve one workflow run by ID.
    """

    with _get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM workflow_runs
            WHERE run_id = ?
            """,
            (run_id,),
        ).fetchone()

    if row is None:
        return None

    return _row_to_workflow_run(row)


def list_workflow_runs(
    client_id: Optional[str] = None,
    limit: int = 50,
) -> List[WorkflowRun]:
    """
    Retrieve recent workflow runs, optionally filtered by client.
    """

    with _get_connection() as connection:
        if client_id:
            rows = connection.execute(
                """
                SELECT *
                FROM workflow_runs
                WHERE client_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (
                    client_id,
                    limit,
                ),
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT *
                FROM workflow_runs
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

    return [
        _row_to_workflow_run(row)
        for row in rows
    ]


def _row_to_workflow_run(
    row: sqlite3.Row,
) -> WorkflowRun:
    """
    Convert a SQLite row into a WorkflowRun model.
    """

    return WorkflowRun(
        run_id=row["run_id"],
        client_id=row["client_id"],
        workflow=row["workflow"],
        status=row["status"],
        inputs=json.loads(row["inputs"]),
        outputs=json.loads(row["outputs"]),
        provider=row["provider"],
        model=row["model"],
        error_message=row["error_message"],
        created_at=row["created_at"],
        completed_at=row["completed_at"],
    )