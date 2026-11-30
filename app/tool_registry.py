import logging
from dataclasses import dataclass
from typing import Any, Callable, Literal
from tools.sales_tool import query_sales
from tools.knowledge_tool import search_kb
from tools.calculator_tool import calculate
from tools.email_tool import draft_email
from tools.crm_tool import update_crm

logger = logging.getLogger(__name__)

RiskLevel = Literal["READ", "WRITE", "SEND_DELETE"]

@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    parameters: dict[str, Any]
    risk_level: RiskLevel
    handler: Callable[..., Any]

class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")

        if not callable(tool.handler):
            raise ValueError(f"Invalid handler: {tool.name}")

        self._tools[tool.name] = tool
        logger.info("Tool registered: %s", tool.name)

    def get(self, name: str) -> ToolDefinition:
        tool = self._tools.get(name)

        if tool is None:
            raise KeyError(f"Unknown tool: {name}")

        return tool

    def list_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
                "risk_level": tool.risk_level,
            }
            for tool in self._tools.values()
        ]

    def execute(self, name: str, arguments: dict[str, Any]) -> Any:
        tool = self.get(name)

        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a JSON object.")

        try:
            return tool.handler(**arguments)
        except Exception:
            logger.exception("Tool execution failed: %s", name)
            raise

def create_tool_registry() -> ToolRegistry:
    """Create and register all five application tools."""

    definitions = [
        ToolDefinition(
            name="query_sales",
            description="Retrieve monthly sales from the database.",
            parameters={
                "type": "object",
                "properties": {
                    "month": {"type": "string"},
                },
                "required": ["month"],
                "additionalProperties": False,
            },
            risk_level="READ",
            handler=query_sales,
        ),
        ToolDefinition(
            name="search_kb",
            description="Search company policy documents.",
            parameters={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                },
                "required": ["query"],
                "additionalProperties": False,
            },
            risk_level="READ",
            handler=search_kb,
        ),
        ToolDefinition(
            name="calculate",
            description="Safely calculate mathematical expressions.",
            parameters={
                "type": "object",
                "properties": {
                    "expression": {"type": "string"},
                },
                "required": ["expression"],
                "additionalProperties": False,
            },
            risk_level="READ",
            handler=calculate,
        ),
        ToolDefinition(
            name="draft_email",
            description="Create an email draft without sending it.",
            parameters={
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["to", "subject", "body"],
                "additionalProperties": False,
            },
            risk_level="WRITE",
            handler=draft_email,
        ),
        ToolDefinition(
            name="update_crm",
            description="Prepare a mock CRM customer record update.",
            parameters={
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string"},
                    "updates": {"type": "object"},
                },
                "required": ["customer_id", "updates"],
                "additionalProperties": False,
            },
            risk_level="SEND_DELETE",
            handler=update_crm,
        ),
    ]

    registry = ToolRegistry()

    for definition in definitions:
        registry.register(definition)

    logger.info("All %d tools registered.", len(definitions))
    return registry