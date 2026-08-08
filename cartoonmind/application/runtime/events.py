"""AI Runtime lifecycle events.

Defines Pydantic models for events dispatched during the request execution lifecycle.
"""

from datetime import datetime

from pydantic import BaseModel, Field

from cartoonmind.domain.models import CorrelationId, RequestId


class RuntimeEvent(BaseModel):
    """Abstract base model for all lifecycle events emitted by the AI Runtime."""

    request_id: RequestId
    correlation_id: CorrelationId
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class RuntimeStarted(RuntimeEvent):
    """Dispatched when the AIRuntime begins processing a query request."""

    query: str = Field(min_length=1)


class StageStarted(RuntimeEvent):
    """Dispatched when a specific pipeline execution stage begins."""

    stage: str = Field(min_length=1)


class StageCompleted(RuntimeEvent):
    """Dispatched when a specific pipeline execution stage finishes successfully."""

    stage: str = Field(min_length=1)
    duration_seconds: float = Field(ge=0.0)


class StageFailed(RuntimeEvent):
    """Dispatched when a specific pipeline execution stage encounters an error."""

    stage: str = Field(min_length=1)
    error_message: str = Field(min_length=1)
    duration_seconds: float = Field(ge=0.0)


class RuntimeCompleted(RuntimeEvent):
    """Dispatched when the entire query execution pipeline completes successfully."""

    total_duration_seconds: float = Field(ge=0.0)


class RuntimeCancelled(RuntimeEvent):
    """Dispatched when request execution is cancelled by request controls."""

    reason: str = Field(min_length=1)
    total_duration_seconds: float = Field(ge=0.0)


class RuntimeErrorEvent(RuntimeEvent):
    """Dispatched when query execution encounters an unhandled runtime error."""

    error_message: str = Field(min_length=1)
    total_duration_seconds: float = Field(ge=0.0)
