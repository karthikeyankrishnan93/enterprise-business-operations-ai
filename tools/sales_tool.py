import logging
import re
from app.database import get_connection

logger = logging.getLogger(__name__)


def query_sales(month: str) -> float:
    """Retrieve sales for the requested month."""

    if not isinstance(month, str) or not month.strip():
        raise ValueError("Month must be a non-empty string.")

    try:
        normalized_month = re.sub(
            r"\s+\d{4}$",
            "",
            month.strip(),
        ).strip()

        with get_connection() as connection:
            result = connection.execute(
                "SELECT total_sales FROM sales WHERE LOWER(month) = LOWER(?)",
                (normalized_month,),
            ).fetchone()

        if result is None:
            raise ValueError(
                f"No sales data found for {normalized_month}."
            )

        logger.info(
            "Sales retrieved for month: %s",
            normalized_month,
        )

        return float(result["total_sales"])

    except ValueError:
        raise

    except Exception:
        logger.exception(
            "Sales query failed for month: %s",
            normalized_month,
        )
        raise