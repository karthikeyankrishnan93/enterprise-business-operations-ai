import logging
import sqlite3
import time
from collections import defaultdict, deque
from app.config import MAX_ITERATIONS, MAX_RUNS_PER_HOUR, MAX_TOKENS_PER_RUN

logger = logging.getLogger(__name__)

class CostController:
    """Enforce token, iteration and hourly execution limits."""

    def __init__(self) -> None:
        self._hourly_runs: dict[str, deque[float]] = defaultdict(deque)

    def check_token_budget(self, tokens_used: int) -> bool:
        """Check whether the run is within its token budget."""

        if tokens_used < 0:
            raise ValueError("Token usage cannot be negative.")

        if tokens_used >= MAX_TOKENS_PER_RUN:
            logger.warning("Token budget exhausted.")
            return False

        return True

    def check_step_limit(self, step: int) -> bool:
        """Check whether another agent step is allowed."""

        if step < 1:
            raise ValueError("Step must be greater than zero.")

        if step > MAX_ITERATIONS:
            logger.warning("Maximum agent iteration limit reached.")
            return False

        return True

    def check_run_limit(self, user_id: str) -> bool:
        """Check and record whether a user can start another run."""

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID must not be empty.")

        now = time.time()
        cutoff = now - 3600

        user_runs = self._hourly_runs[user_id.strip()]

        while user_runs and user_runs[0] <= cutoff:
            user_runs.popleft()

        if len(user_runs) >= MAX_RUNS_PER_HOUR:
            logger.warning("Hourly run limit exceeded for user: %s", user_id)
            return False

        user_runs.append(now)
        logger.info("Run usage accepted for user: %s", user_id)

        return True

    def get_usage(self, user_id: str) -> dict[str, int]:
        """Return current hourly usage for a user."""

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID must not be empty.")

        now = time.time()
        cutoff = now - 3600
        user_runs = self._hourly_runs[user_id.strip()]

        while user_runs and user_runs[0] <= cutoff:
            user_runs.popleft()

        return {
            "runs_this_hour": len(user_runs),
            "maximum_runs_per_hour": MAX_RUNS_PER_HOUR,
            "remaining_runs": max(
                0,
                MAX_RUNS_PER_HOUR - len(user_runs),
            ),
        }