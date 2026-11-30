from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

class AgentRequest(BaseModel):
    goal: str = Field(min_length=3, max_length=2000)

class ToolCall(BaseModel):
    tool_name: str = Field(min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)

class ToolResult(BaseModel):
    success: bool
    tool_name: str
    observation: str
    error: str | None = None

class AgentStep(BaseModel):
    step: int = Field(ge=1)
    thought: str
    action: str | None = None
    action_input: dict[str, Any] = Field(default_factory=dict)
    observation: str | None = None
    tokens: int = Field(default=0, ge=0)
    status: Literal[
        "RUNNING", "SUCCESS", "FAILED", "PENDING", "REJECTED"
    ]

class AgentResponse(BaseModel):
    run_id: str
    goal: str
    answer: str | None = None
    status: str
    steps: list[AgentStep] = Field(default_factory=list)
    tokens_used: int = Field(default=0, ge=0)

class ApprovalRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=500)

class PendingActionResponse(BaseModel):
    id: int
    run_id: str
    tool_name: str
    action_input: dict[str, Any]
    status: str

    model_config = ConfigDict(from_attributes=True)