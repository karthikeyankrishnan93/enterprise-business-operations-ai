import logging
from typing import Literal
from app.tool_registry import ToolRegistry

logger = logging.getLogger(__name__)

RiskLevel = Literal["READ", "WRITE", "SEND_DELETE"]

def classify_risk(
    tool_name: str,
    registry: ToolRegistry,
) -> RiskLevel:
    """Return the registered risk level of a tool."""

    try:
        tool = registry.get(tool_name)
        risk_level = tool.risk_level

        logger.info(
            "Tool risk classified: %s -> %s",
            tool_name,
            risk_level,
        )

        return risk_level

    except KeyError:
        logger.warning("Unknown tool cannot be classified: %s", tool_name)
        raise