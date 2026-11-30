import json
import logging
import sqlite3
from typing import Any
from app.database import get_connection
from app.tool_registry import ToolRegistry

logger = logging.getLogger(__name__)

class ApprovalManager:
    """Manage approval and execution of sensitive tool actions."""

    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def request_approval(
        self,
        run_id: str,
        tool_name: str,
        action_input: dict[str, Any],
    ) -> int:
        """Store a sensitive action for human approval."""

        if not run_id.strip():
            raise ValueError("Run ID must not be empty.")

        tool = self.registry.get(tool_name)

        if tool.risk_level != "SEND_DELETE":
            raise ValueError("Approval is only required for SEND_DELETE tools.")

        if not isinstance(action_input, dict):
            raise ValueError("Action input must be a dictionary.")

        json_input = json.dumps(action_input)

        try:
            with get_connection() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO pending_actions
                    (run_id, tool_name, action_input, status)
                    VALUES (?, ?, ?, 'PENDING')
                    """,
                    (run_id, tool_name, json_input),
                )

                action_id = cursor.lastrowid

            if action_id is None:
                raise RuntimeError("Failed to create pending action.")

            logger.info("Action %s submitted for approval.", action_id)
            return int(action_id)

        except sqlite3.Error:
            logger.exception("Failed to create approval request.")
            raise

    def list_pending_actions(self) -> list[dict[str, Any]]:
        """Return all pending approval requests."""

        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, run_id, tool_name, action_input, status
                FROM pending_actions
                WHERE status = 'PENDING'
                ORDER BY id
                """
            ).fetchall()

        return [
            {
                "id": row["id"],
                "run_id": row["run_id"],
                "tool_name": row["tool_name"],
                "action_input": json.loads(row["action_input"]),
                "status": row["status"],
            }
            for row in rows
        ]

    def review_action(
        self,
        action_id: int,
        approved: bool,
    ) -> dict[str, Any]:
        """Approve or reject a pending action."""

        if not isinstance(approved, bool):
            raise ValueError("Approval decision must be boolean.")

        new_status = "APPROVED" if approved else "REJECTED"

        try:
            with get_connection() as connection:
                cursor = connection.execute(
                    """
                    UPDATE pending_actions
                    SET status = ?, reviewed_at = CURRENT_TIMESTAMP
                    WHERE id = ? AND status = 'PENDING'
                    """,
                    (new_status, action_id),
                )

                if cursor.rowcount != 1:
                    raise ValueError(
                        "Pending action not found or already reviewed."
                    )

                row = connection.execute(
                    """
                    SELECT id, run_id, tool_name, action_input, status
                    FROM pending_actions
                    WHERE id = ?
                    """,
                    (action_id,),
                ).fetchone()

            logger.info(
                "Action %s reviewed: %s",
                action_id,
                new_status,
            )

            return {
                "id": row["id"],
                "run_id": row["run_id"],
                "tool_name": row["tool_name"],
                "action_input": json.loads(row["action_input"]),
                "status": row["status"],
            }

        except sqlite3.Error:
            logger.exception("Approval review failed.")
            raise

    def execute_approved_action(self, action_id: int) -> Any:
        """Execute an action only after explicit human approval."""

        try:
            with get_connection() as connection:
                cursor = connection.execute(
                    """
                    UPDATE pending_actions
                    SET status = 'EXECUTED'
                    WHERE id = ? AND status = 'APPROVED'
                    """,
                    (action_id,),
                )

                if cursor.rowcount != 1:
                    raise ValueError(
                        "Action must be approved before execution."
                    )

                row = connection.execute(
                    """
                    SELECT tool_name, action_input
                    FROM pending_actions
                    WHERE id = ?
                    """,
                    (action_id,),
                ).fetchone()

            arguments = json.loads(row["action_input"])

            result = self.registry.execute(
                row["tool_name"],
                arguments,
            )

            logger.info("Approved action %s executed.", action_id)
            return result

        except Exception:
            logger.exception("Approved action execution failed.")

            with get_connection() as connection:
                connection.execute(
                    """
                    UPDATE pending_actions
                    SET status = 'APPROVED'
                    WHERE id = ? AND status = 'EXECUTED'
                    """,
                    (action_id,),
                )

            raise