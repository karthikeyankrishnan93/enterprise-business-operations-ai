import logging
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

APP_NAME = os.getenv("APP_NAME", "EnterpriseOps AI")
APP_ENV = os.getenv("APP_ENV", "development").lower()
DEBUG = os.getenv("DEBUG", "false").lower() in {"true", "1", "yes"}

DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH", "data/enterpriseops.db")
)
if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = BASE_DIR / DATABASE_PATH

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
).strip()

MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "15"))
MAX_TOKENS_PER_RUN = int(os.getenv("MAX_TOKENS_PER_RUN", "4000"))
MAX_TOOL_RETRIES = int(os.getenv("MAX_TOOL_RETRIES", "2"))

SHORT_TERM_MEMORY_LIMIT = int(os.getenv("SHORT_TERM_MEMORY_LIMIT", "10"))
LONG_TERM_MEMORY_LIMIT = int(os.getenv("LONG_TERM_MEMORY_LIMIT", "3"))

MAX_RUNS_PER_HOUR = int(os.getenv("MAX_RUNS_PER_HOUR", "5"))

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_FILE = Path(os.getenv("LOG_FILE", "logs/agent.log"))
if not LOG_FILE.is_absolute():
    LOG_FILE = BASE_DIR / LOG_FILE


def validate_configuration() -> None:
    """Validate application settings."""

    settings = {
        "MAX_ITERATIONS": MAX_ITERATIONS,
        "MAX_TOKENS_PER_RUN": MAX_TOKENS_PER_RUN,
        "MAX_TOOL_RETRIES": MAX_TOOL_RETRIES,
        "SHORT_TERM_MEMORY_LIMIT": SHORT_TERM_MEMORY_LIMIT,
        "LONG_TERM_MEMORY_LIMIT": LONG_TERM_MEMORY_LIMIT,
        "MAX_RUNS_PER_HOUR": MAX_RUNS_PER_HOUR,
    }

    for name, value in settings.items():
        if value <= 0:
            raise ValueError(
                f"{name} must be greater than zero."
            )

    if APP_ENV not in {"development", "testing", "production"}:
        raise ValueError(f"Invalid APP_ENV: {APP_ENV}")

    if LOG_LEVEL not in {
        "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
    }:
        raise ValueError(f"Invalid LOG_LEVEL: {LOG_LEVEL}")

    if not GROQ_MODEL:
        raise ValueError("GROQ_MODEL must not be empty.")


def setup_logging() -> None:
    """Configure application logging."""

    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

        logging.basicConfig(
            level=getattr(logging, LOG_LEVEL),
            format=(
                "%(asctime)s | %(levelname)s | "
                "%(name)s | %(message)s"
            ),
            handlers=[
                logging.FileHandler(
                    LOG_FILE,
                    encoding="utf-8"
                ),
                logging.StreamHandler(),
            ],
            force=True,
        )

    except OSError as exc:
        raise RuntimeError(
            "Logging configuration failed."
        ) from exc


validate_configuration()
setup_logging()

logger = logging.getLogger(__name__)
logger.info("%s configuration loaded.", APP_NAME)