import logging

logger = logging.getLogger(__name__)

def draft_email(to: str, subject: str, body: str) -> dict[str, str]:
    """Create an email draft without sending it."""

    fields = {
        "Recipient": to,
        "Subject": subject,
        "Body": body,
    }

    for field_name, value in fields.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must not be empty.")

    if "@" not in to or to.count("@") != 1:
        raise ValueError("Recipient must be a valid email address.")

    draft = {
        "to": to.strip(),
        "subject": subject.strip(),
        "body": body.strip(),
        "status": "DRAFTED_NOT_SENT",
    }

    logger.info("Email draft created for recipient: %s", to.strip())

    return draft