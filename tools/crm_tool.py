import logging
from typing import Any

logger = logging.getLogger(__name__)

def update_crm(
    customer_id: str,
    updates: dict[str, Any],
) -> dict[str, Any]:
    """Create a mock CRM update without changing an external system."""

    if not isinstance(customer_id, str) or not customer_id.strip():
        raise ValueError("Customer ID must not be empty.")

    if not isinstance(updates, dict) or not updates:
        raise ValueError("Updates must be a non-empty dictionary.")

    allowed_fields = {
        "name",
        "email",
        "phone",
        "status",
        "address",
    }

    invalid_fields = set(updates) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Unsupported CRM fields: {', '.join(sorted(invalid_fields))}"
        )

    for field, value in updates.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid value for CRM field: {field}")

    result = {
        "customer_id": customer_id.strip(),
        "updates": updates.copy(),
        "status": "MOCK_UPDATE_COMPLETED",
    }

    logger.info("Mock CRM update prepared for customer: %s", customer_id)

    return result