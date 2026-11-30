import pytest
from app import database
from app.approval import ApprovalManager
from app.tool_registry import create_tool_registry


@pytest.fixture
def approval_manager(tmp_path, monkeypatch):
    """Create an isolated database for approval tests."""

    test_db = tmp_path / "test_approval.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    database.initialize_database()

    registry = create_tool_registry()
    return ApprovalManager(registry)


@pytest.fixture
def pending_action(approval_manager):
    """Create a pending CRM approval request."""

    return approval_manager.request_approval(
        run_id="approval_test_run",
        tool_name="update_crm",
        action_input={
            "customer_id": "CUST-1001",
            "updates": {
                "status": "inactive"
            },
        },
    )


def test_request_approval(pending_action):
    assert isinstance(pending_action, int)
    assert pending_action > 0


def test_pending_action_has_correct_status(pending_action):
    with database.get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT status FROM pending_actions WHERE id = ?",
            (pending_action,),
        )
        row = cursor.fetchone()

    assert row is not None
    assert row["status"] == "PENDING"


def test_pending_action_has_correct_tool(pending_action):
    with database.get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT tool_name FROM pending_actions WHERE id = ?",
            (pending_action,),
        )
        row = cursor.fetchone()

    assert row is not None
    assert row["tool_name"] == "update_crm"


def test_approve_action(approval_manager, pending_action):
    result = approval_manager.review_action(
        pending_action,
        approved=True,
    )

    assert result is not None


def test_reject_action(approval_manager, pending_action):
    result = approval_manager.review_action(
        pending_action,
        approved=False,
    )

    assert result is not None


def test_approved_action_executes(
    approval_manager,
    pending_action,
):
    approval_manager.review_action(
        pending_action,
        approved=True,
    )

    result = approval_manager.execute_approved_action(
        pending_action
    )

    assert result is not None
    assert result["customer_id"] == "CUST-1001"
    assert result["updates"]["status"] == "inactive"
    assert result["status"] == "MOCK_UPDATE_COMPLETED"


def test_pending_action_cannot_execute_without_approval(
    approval_manager,
    pending_action,
):
    with pytest.raises(Exception):
        approval_manager.execute_approved_action(
            pending_action
        )


def test_invalid_action_id(approval_manager):
    with pytest.raises(Exception):
        approval_manager.execute_approved_action(99999)