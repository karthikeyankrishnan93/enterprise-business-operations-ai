import pytest
from types import SimpleNamespace
from pydantic import BaseModel
from fastapi.testclient import TestClient
from app import api

class FakeResponse(BaseModel):
    run_id: str = "test-run-001"
    goal: str = "Show March sales"
    answer: str = "March sales are 482000"
    status: str = "SUCCESS"
    steps: list = []
    tokens_used: int = 100

class FakeCostController:
    def get_usage(self, user_id):
        return {
            "total_runs": 2,
            "max_runs": 5,
            "remaining_runs": 3,
        }

class FakeAgent:
    def __init__(self):
        self.cost = FakeCostController()
        self.response = FakeResponse()
        self.raise_error = False

    def run(self, goal, user_id="default"):
        if self.raise_error:
            raise RuntimeError("Agent failure")

        return self.response

class FakeApprovalManager:
    def __init__(self):
        self.actions = [
            {
                "id": 1,
                "run_id": "test-run-001",
                "tool_name": "update_crm",
                "status": "PENDING",
            }
        ]

    def list_pending_actions(self):
        return self.actions

    def review_action(self, action_id, approved):
        if action_id != 1:
            raise ValueError("Invalid action ID")

        return {
            "action_id": action_id,
            "run_id": "test-run-001",
            "status": "APPROVED" if approved else "REJECTED",
        }

    def execute_approved_action(self, action_id):
        return {
            "customer_id": "CUST-1001",
            "status": "MOCK_UPDATE_COMPLETED",
        }

@pytest.fixture
def client(monkeypatch):
    """Create a test client with mocked dependencies."""

    fake_agent = FakeAgent()
    fake_approval = FakeApprovalManager()

    monkeypatch.setattr(api, "agent", fake_agent)
    monkeypatch.setattr(api, "approval_manager", fake_approval)

    monkeypatch.setattr(
        api,
        "get_run_steps",
        lambda run_id: [
            {
                "run_id": run_id,
                "step": 1,
                "status": "SUCCESS",
            }
        ],
    )

    monkeypatch.setattr(
        api,
        "update_pending_step",
        lambda **kwargs: None,
    )

    return TestClient(api.app), fake_agent

def test_health_check(client):
    test_client, _ = client

    response = test_client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_run_agent_success(client):
    test_client, _ = client

    response = test_client.post(
        "/run",
        json={
            "goal": "Show March sales",
            "user_id": "test_user",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "SUCCESS"
    assert response.json()["tokens_used"] == 100

def test_run_agent_invalid_request(client):
    test_client, _ = client

    response = test_client.post(
        "/run",
        json={
            "goal": "",
            "user_id": "test_user",
        },
    )

    assert response.status_code == 422

def test_run_agent_limit_reached(client):
    test_client, fake_agent = client

    fake_agent.response = FakeResponse(
        status="LIMIT_REACHED",
        answer="Hourly execution limit reached",
    )

    response = test_client.post(
        "/run",
        json={"goal": "Show March sales"},
    )

    assert response.status_code == 429

def test_run_agent_internal_error(client):
    test_client, fake_agent = client
    fake_agent.raise_error = True

    response = test_client.post(
        "/run",
        json={"goal": "Show March sales"},
    )

    assert response.status_code == 500

def test_get_pending_actions(client):
    test_client, _ = client

    response = test_client.get("/pending-actions")

    assert response.status_code == 200
    assert response.json()["count"] == 1
    assert response.json()["pending_actions"][0]["tool_name"] == "update_crm"

def test_approve_action(client):
    test_client, _ = client

    response = test_client.post("/approve/1")

    assert response.status_code == 200
    assert response.json()["approval"]["status"] == "APPROVED"
    assert response.json()["execution"]["status"] == "MOCK_UPDATE_COMPLETED"

def test_reject_action(client):
    test_client, _ = client

    response = test_client.post("/reject/1")

    assert response.status_code == 200
    assert response.json()["result"]["status"] == "REJECTED"

def test_approve_invalid_action(client):
    test_client, _ = client

    response = test_client.post("/approve/999")

    assert response.status_code == 400

def test_reject_invalid_action(client):
    test_client, _ = client

    response = test_client.post("/reject/999")

    assert response.status_code == 400

def test_get_run_audit(client):
    test_client, _ = client

    response = test_client.get("/runs/test-run-001")

    assert response.status_code == 200
    assert response.json()["run_id"] == "test-run-001"
    assert response.json()["total_steps"] == 1

def test_get_run_audit_not_found(client, monkeypatch):
    test_client, _ = client

    monkeypatch.setattr(
        api,
        "get_run_steps",
        lambda run_id: [],
    )

    response = test_client.get("/runs/unknown-run")

    assert response.status_code == 404

def test_get_usage(client):
    test_client, _ = client

    response = test_client.get(
        "/usage",
        params={"user_id": "test_user"},
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == "test_user"
    assert response.json()["usage"]["total_runs"] == 2