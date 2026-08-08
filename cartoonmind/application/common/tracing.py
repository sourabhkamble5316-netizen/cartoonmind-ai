"""Application Tracing Models.

Defines Pydantic models for request timelines, profiling steps, and events logging.
"""

import contextvars
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

# Request-scoped transaction identifiers
request_id_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "request_id", default=""
)
correlation_id_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "correlation_id", default=""
)


class TraceEvent(BaseModel):
    """Specific event payload log inside an execution transaction."""

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    action: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)


class TraceStep(BaseModel):
    """Timings profiling check for a specific pipeline task."""

    stage: str = Field(min_length=1)
    duration_seconds: float = Field(default=0.0, ge=0.0)
    action: str = Field(min_length=1)


class ExecutionTrace(BaseModel):
    """Consolidated traces representing step timelines for a query request
    transaction.
    """

    request_id: str = Field(min_length=1)
    correlation_id: str = Field(min_length=1)
    steps: list[TraceStep] = Field(default_factory=list)
    events: list[TraceEvent] = Field(default_factory=list)


class StageMetrics(BaseModel):
    """Timing and outcome profiling constraints for execution stages."""

    stage: str = Field(min_length=1)
    duration_seconds: float = Field(default=0.0, ge=0.0)
    status: str = Field(min_length=1)
