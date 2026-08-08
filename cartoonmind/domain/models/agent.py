"""Domain entities and enums representing Agentic states and tracing executions.

Defines tracking markers for request execution pipelines.
"""

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AgentStatus(StrEnum):
    """Execution status for agent nodes."""

    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class CorrelationId(BaseModel):
    """Value object representing request execution Correlation ID."""

    model_config = ConfigDict(frozen=True)

    value: str = Field(min_length=1, max_length=128)


class RequestId(BaseModel):
    """Value object representing unique incoming request ID."""

    model_config = ConfigDict(frozen=True)

    value: str = Field(min_length=1, max_length=128)


class AgentExecution(BaseModel):
    """Domain model tracking agent execution traces."""

    execution_id: str = Field(min_length=1, max_length=128)
    correlation_id: CorrelationId
    request_id: RequestId
    status: AgentStatus = Field(default=AgentStatus.IDLE)
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: datetime | None = Field(default=None)
    logs: list[str] = Field(default_factory=list)


class RuntimeState(BaseModel):
    """Domain model representing active Agentic loop states."""

    execution: AgentExecution
    current_node: str = Field(min_length=1, max_length=128)
    state_data: dict[str, Any] = Field(default_factory=dict)
