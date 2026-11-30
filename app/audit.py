import logging
import re
from typing import Any
from app.database import get_connection

logger = logging.getLogger(__name__)

def mask_sensitive_data(value: Any) -> str:
    """Mask phone numbers, emails and card numbers before logging."""

    text = str(value)

    patterns = {
        "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "PHONE": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
        "CARD": r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)",
    }

    for label, pattern in patterns.items():
        text = re.sub(pattern, f"[{label}_REDACTED]", text)

    return text

def log_step(
    run_id: str,
    step: int,
    thought: str,
    action: str | None = None,
    action_input: dict[str, Any] | None = None,
    observation: str | None = None,
    tokens: int = 0,
    status: str = "RUNNING",
) -> int:
    """Record one agent execution step with sensitive data masked."""

    if not run_id.strip():
        raise ValueError("Run ID must not be empty.")

    if step < 1:
        raise ValueError("Step must be greater than zero.")

    if tokens < 0:
        raise ValueError("Token count cannot be negative.")

    allowed_statuses = {
        "RUNNING",
        "SUCCESS",
        "FAILED",
        "PENDING",
        "REJECTED",
    }

    if status not in allowed_statuses:
        raise ValueError("Invalid audit status.")

    safe_thought = mask_sensitive_data(thought)

    safe_action = (
        mask_sensitive_data(action)
        if action is not None
        else None
    )

    safe_input = mask_sensitive_data(action_input or {})

    safe_observation = (
        mask_sensitive_data(observation)
        if observation is not None
        else None
    )

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO agent_steps (
                    run_id,
                    step,
                    thought,
                    action,
                    action_input,
                    observation,
                    tokens,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    step,
                    safe_thought,
                    safe_action,
                    safe_input,
                    safe_observation,
                    tokens,
                    status,
                ),
            )

            record_id = cursor.lastrowid

        logger.info(
            "Audit step recorded: run_id=%s step=%s",
            run_id,
            step,
        )

        return int(record_id)

    except Exception:
        logger.exception("Failed to record audit step.")
        raise

def update_pending_step(
    run_id: str,
    status: str,
    observation: str,
) -> None:
    """Update pending audit step after approval or rejection."""

    if not isinstance(run_id, str) or not run_id.strip():
        raise ValueError("Run ID must not be empty.")

    if status not in {"SUCCESS", "REJECTED"}:
        raise ValueError("Invalid audit status.")

    safe_observation = mask_sensitive_data(observation)

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE agent_steps
                SET status = ?, observation = ?
                WHERE id = (
                    SELECT id
                    FROM agent_steps
                    WHERE run_id = ?
                    AND status = 'PENDING'
                    ORDER BY id DESC
                    LIMIT 1
                )
                """,
                (
                    status,
                    safe_observation,
                    run_id.strip(),
                ),
            )

            if cursor.rowcount != 1:
                raise ValueError(
                    "Pending audit step not found."
                )

        logger.info(
            "Pending audit step updated: run_id=%s status=%s",
            run_id,
            status,
        )

    except Exception:
        logger.exception("Failed to update pending audit step.")
        raise

def get_run_steps(run_id: str) -> list[dict[str, Any]]:
    """Retrieve audit records for a specific agent run."""

    if not isinstance(run_id, str) or not run_id.strip():
        raise ValueError("Run ID must not be empty.")

    try:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    run_id,
                    timestamp,
                    step,
                    thought,
                    action,
                    action_input,
                    observation,
                    tokens,
                    status
                FROM agent_steps
                WHERE run_id = ?
                ORDER BY step, id
                """,
                (run_id.strip(),),
            ).fetchall()

        return [dict(row) for row in rows]

    except Exception:
        logger.exception("Failed to retrieve audit records.")
        raise