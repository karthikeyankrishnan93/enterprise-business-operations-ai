import logging
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
from app.config import DATABASE_PATH

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    month TEXT NOT NULL UNIQUE,
    total_sales REAL NOT NULL CHECK(total_sales >= 0)
);

CREATE TABLE IF NOT EXISTS pending_actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    tool_name TEXT NOT NULL,
    action_input TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING'
        CHECK(status IN ('PENDING', 'APPROVED', 'REJECTED', 'EXECUTED')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TEXT
);

CREATE TABLE IF NOT EXISTS agent_steps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    step INTEGER NOT NULL,
    thought TEXT,
    action TEXT,
    action_input TEXT,
    observation TEXT,
    tokens INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_pending_actions_status
ON pending_actions(status);

CREATE INDEX IF NOT EXISTS idx_agent_steps_run_id
ON agent_steps(run_id);
"""

@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Provide a managed SQLite database connection."""

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30,
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 30000")

    try:
        yield connection
        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        logger.exception("Database transaction failed.")
        raise
    finally:
        connection.close()

def initialize_database() -> None:
    """Create database tables and indexes."""

    try:
        Path(DATABASE_PATH).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with get_connection() as connection:
            connection.executescript(SCHEMA)

        logger.info("Database initialized successfully.")

    except (OSError, sqlite3.Error):
        logger.exception("Database initialization failed.")
        raise

def seed_sales_data() -> None:
    """Insert sample sales data without overwriting existing records."""

    sample_sales = [
        ("January", 425000),
        ("February", 450000),
        ("March", 482000),
        ("April", 510000),
        ("May", 495000),
        ("June", 530000),
        ("July", 550000),
        ("August", 575000),
        ("September", 590000),
        ("October", 620000),
        ("November", 645000),
        ("December", 680000),
    ]

    try:
        with get_connection() as connection:
            connection.executemany(
                """
                INSERT INTO sales (month, total_sales)
                VALUES (?, ?)
                ON CONFLICT(month) DO NOTHING
                """,
                sample_sales,
            )

        logger.info("Sample sales data initialized.")

    except sqlite3.Error:
        logger.exception("Sales data initialization failed.")
        raise

def initialize_application_database() -> None:
    """Initialize schema and sample data."""

    initialize_database()
    seed_sales_data()

def get_database_health() -> bool:
    """Check whether the database is accessible."""

    try:
        with get_connection() as connection:
            connection.execute("SELECT 1").fetchone()

        return True

    except sqlite3.Error:
        logger.exception("Database health check failed.")
        return False