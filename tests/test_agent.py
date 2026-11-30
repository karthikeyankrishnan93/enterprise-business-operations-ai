import json
import pytest
from app.agent import EnterpriseAgent
from app.tool_registry import ToolDefinition, ToolRegistry

@pytest.fixture
def agent():
    """Create an agent instance without calling the Groq API."""

    instance = EnterpriseAgent.__new__(EnterpriseAgent)

    registry = ToolRegistry()

    registry.register(
        ToolDefinition(
            name="query_sales",
            description="Retrieve sales data",
            parameters={
                "type": "object",
                "properties": {
                    "month": {"type": "string"},
                },
                "required": ["month"],
                "additionalProperties": False,
            },
            risk_level="READ",
            handler=lambda month: {"month": month},
        )
    )

    instance.registry = registry

    return instance

def test_sales_question_requires_sales_tool():
    tools = EnterpriseAgent._required_tools_for_goal(
        "What are the March sales?"
    )

    assert "query_sales" in tools

def test_policy_question_requires_knowledge_tool():
    tools = EnterpriseAgent._required_tools_for_goal(
        "Explain the company leave policy"
    )

    assert "search_kb" in tools

def test_percentage_question_requires_calculator():
    tools = EnterpriseAgent._required_tools_for_goal(
        "What is 12% of March sales?"
    )

    assert "query_sales" in tools
    assert "calculate" in tools

def test_email_request_requires_email_tool():
    tools = EnterpriseAgent._required_tools_for_goal(
        "Please draft an email to the customer"
    )

    assert "draft_email" in tools

def test_explicit_crm_request_requires_crm_tool():
    tools = EnterpriseAgent._required_tools_for_goal(
        "Update CRM customer record"
    )

    assert "update_crm" in tools

def test_multiple_required_tools_are_unique():
    tools = EnterpriseAgent._required_tools_for_goal(
        "Calculate 12% of March sales"
    )

    assert tools.count("query_sales") == 1
    assert tools.count("calculate") == 1

def test_valid_tool_arguments(agent):
    agent._validate_arguments(
        "query_sales",
        {"month": "March"},
    )

def test_missing_required_argument(agent):
    with pytest.raises(ValueError):
        agent._validate_arguments(
            "query_sales",
            {},
        )

def test_unexpected_argument(agent):
    with pytest.raises(ValueError):
        agent._validate_arguments(
            "query_sales",
            {
                "month": "March",
                "customer_id": "CUST-1001",
            },
        )

def test_invalid_argument_type(agent):
    with pytest.raises(ValueError):
        agent._validate_arguments(
            "query_sales",
            {"month": 123},
        )

def test_unknown_tool_validation(agent):
    with pytest.raises(KeyError):
        agent._validate_arguments(
            "unknown_tool",
            {},
        )

def test_serialize_string_result():
    result = EnterpriseAgent._serialize_result(
        "Sales retrieved successfully"
    )

    assert result == "Sales retrieved successfully"

def test_serialize_dictionary_result():
    result = EnterpriseAgent._serialize_result(
        {"month": "March", "sales": 482000}
    )

    parsed = json.loads(result)

    assert parsed["month"] == "March"
    assert parsed["sales"] == 482000