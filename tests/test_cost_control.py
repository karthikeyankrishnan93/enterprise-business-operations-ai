import pytest
from app.cost_control import CostController

@pytest.fixture
def controller():
    return CostController()

def test_token_budget_within_limit(controller):
    assert controller.check_token_budget(100) is True

def test_token_budget_exceeded(controller):
    from app.config import MAX_TOKENS_PER_RUN

    assert (
        controller.check_token_budget(MAX_TOKENS_PER_RUN)
        is False
    )

def test_valid_step_limit(controller):
    assert controller.check_step_limit(1) is True

def test_step_limit_exceeded(controller):
    from app.config import MAX_ITERATIONS

    assert controller.check_step_limit(MAX_ITERATIONS + 1) is False

def test_hourly_run_limit(controller):
    from app.config import MAX_RUNS_PER_HOUR

    results = [
        controller.check_run_limit("test_user")
        for _ in range(MAX_RUNS_PER_HOUR + 1)
    ]

    assert all(results[:-1]) is True
    assert results[-1] is False

def test_usage_after_maximum_runs(controller):
    from app.config import MAX_RUNS_PER_HOUR

    for _ in range(MAX_RUNS_PER_HOUR):
        controller.check_run_limit("test_user")

    usage = controller.get_usage("test_user")

    assert usage["runs_this_hour"] == MAX_RUNS_PER_HOUR
    assert usage["remaining_runs"] == 0

def test_empty_user_id_rejected(controller):
    with pytest.raises(ValueError):
        controller.check_run_limit("")

def test_negative_token_usage_rejected(controller):
    with pytest.raises(ValueError):
        controller.check_token_budget(-1)