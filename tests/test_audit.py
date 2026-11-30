import pytest
from app import database
from app.audit import (
    mask_sensitive_data,
    log_step,
    get_run_steps,
    update_pending_step,
)

@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """Create an isolated database for audit tests."""

    test_db = tmp_path / "test_audit.db"

    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    database.initialize_database()

    return test_db

def test_mask_email():
    result = mask_sensitive_data(
        "Contact testuser@gmail.com"
    )

    assert "[EMAIL_REDACTED]" in result
    assert "testuser@gmail.com" not in result

def test_mask_phone():
    result = mask_sensitive_data(
        "Phone number is 9876543210"
    )

    assert "[PHONE_REDACTED]" in result
    assert "9876543210" not in result

def test_mask_card_number():
    result = mask_sensitive_data(
        "Card number is 1234567890123456"
    )

    assert "[CARD_REDACTED]" in result
    assert "1234567890123456" not in result

def test_log_step_creates_audit_record(test_database):
    record_id = log_step(
        run_id="audit_test_1",
        step=1,
        thought="Checking March sales",
        action="query_sales",
        action_input={"month": "March"},
        observation="Sales retrieved successfully",
        tokens=100,
        status="SUCCESS",
    )

    assert isinstance(record_id, int)
    assert record_id > 0

    records = get_run_steps("audit_test_1")

    assert len(records) == 1
    assert records[0]["status"] == "SUCCESS"
    assert records[0]["action"] == "query_sales"

def test_log_step_masks_sensitive_data(test_database):
    log_step(
        run_id="audit_test_2",
        step=1,
        thought="Customer email testuser@gmail.com",
        observation="Phone 9876543210",
        status="SUCCESS",
    )

    records = get_run_steps("audit_test_2")

    assert "[EMAIL_REDACTED]" in records[0]["thought"]
    assert "[PHONE_REDACTED]" in records[0]["observation"]

def test_log_step_rejects_invalid_input(test_database):
    with pytest.raises(ValueError):
        log_step(
            run_id="",
            step=1,
            thought="Test",
        )

    with pytest.raises(ValueError):
        log_step(
            run_id="audit_test",
            step=0,
            thought="Test",
        )

    with pytest.raises(ValueError):
        log_step(
            run_id="audit_test",
            step=1,
            thought="Test",
            tokens=-1,
        )

    with pytest.raises(ValueError):
        log_step(
            run_id="audit_test",
            step=1,
            thought="Test",
            status="INVALID",
        )

def test_update_pending_step(test_database):
    log_step(
        run_id="audit_test_3",
        step=1,
        thought="CRM update awaiting approval",
        action="update_crm",
        status="PENDING",
    )

    update_pending_step(
        run_id="audit_test_3",
        status="SUCCESS",
        observation="CRM update completed",
    )

    records = get_run_steps("audit_test_3")

    assert len(records) == 1
    assert records[0]["status"] == "SUCCESS"
    assert records[0]["observation"] == "CRM update completed"

def test_update_pending_step_rejects_missing_record(
    test_database,
):
    with pytest.raises(ValueError):
        update_pending_step(
            run_id="missing_run",
            status="SUCCESS",
            observation="Completed",
        )

    with pytest.raises(ValueError):
        update_pending_step(
            run_id="missing_run",
            status="INVALID",
            observation="Completed",
        )