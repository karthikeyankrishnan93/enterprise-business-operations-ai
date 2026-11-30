import pytest
from app.tool_registry import (
    ToolDefinition,
    ToolRegistry,
    create_tool_registry,
)

def sample_tool():
    return "Tool executed successfully"

@pytest.fixture
def registry():
    return ToolRegistry()

@pytest.fixture
def sample_definition():
    return ToolDefinition(
        name="sample_tool",
        description="Sample test tool",
        parameters={
            "type": "object",
            "properties": {},
        },
        risk_level="READ",
        handler=sample_tool,
    )

def test_register_tool(registry, sample_definition):
    registry.register(sample_definition)

    tool = registry.get("sample_tool")

    assert tool.name == "sample_tool"
    assert tool.description == "Sample test tool"

def test_duplicate_tool_registration(
    registry,
    sample_definition,
):
    registry.register(sample_definition)

    with pytest.raises(ValueError):
        registry.register(sample_definition)

def test_register_invalid_handler(registry):
    invalid_tool = ToolDefinition(
        name="invalid_tool",
        description="Invalid handler test",
        parameters={},
        risk_level="READ",
        handler=None,
    )

    with pytest.raises(ValueError):
        registry.register(invalid_tool)

def test_get_unknown_tool(registry):
    with pytest.raises(KeyError):
        registry.get("unknown_tool")

def test_list_tools(registry, sample_definition):
    registry.register(sample_definition)

    tools = registry.list_tools()

    assert len(tools) == 1
    assert tools[0]["name"] == "sample_tool"
    assert tools[0]["risk_level"] == "READ"

def test_execute_tool(registry, sample_definition):
    registry.register(sample_definition)

    result = registry.execute(
        "sample_tool",
        {},
    )

    assert result == "Tool executed successfully"

def test_execute_unknown_tool(registry):
    with pytest.raises(KeyError):
        registry.execute("unknown_tool", {})

def test_execute_invalid_arguments(
    registry,
    sample_definition,
):
    registry.register(sample_definition)

    with pytest.raises(ValueError):
        registry.execute(
            "sample_tool",
            "invalid arguments",
        )

def test_execute_tool_handler_error(registry):
    def failing_tool():
        raise RuntimeError("Tool execution failed")

    tool = ToolDefinition(
        name="failing_tool",
        description="Test failing tool",
        parameters={},
        risk_level="READ",
        handler=failing_tool,
    )

    registry.register(tool)

    with pytest.raises(RuntimeError):
        registry.execute("failing_tool", {})

def test_create_tool_registry():
    registry = create_tool_registry()

    tools = registry.list_tools()

    assert len(tools) == 5

def test_registered_tool_names():
    registry = create_tool_registry()

    tool_names = {
        tool["name"]
        for tool in registry.list_tools()
    }

    assert tool_names == {
        "query_sales",
        "search_kb",
        "calculate",
        "draft_email",
        "update_crm",
    }

def test_registered_tool_risk_levels():
    registry = create_tool_registry()

    tools = {
        tool["name"]: tool["risk_level"]
        for tool in registry.list_tools()
    }

    assert tools["query_sales"] == "READ"
    assert tools["search_kb"] == "READ"
    assert tools["calculate"] == "READ"
    assert tools["draft_email"] == "WRITE"
    assert tools["update_crm"] == "SEND_DELETE"