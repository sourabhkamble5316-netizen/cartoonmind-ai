"""Application Metrics Models.

Defines Pydantic structures for tracking token metrics and timing latencies.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class TokenUsage(BaseModel):
    """Token counting metrics for LLM executions."""

    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)
    cached_tokens: int = Field(default=0, ge=0)
    total_tokens: int = Field(default=0, ge=0)


class DurationMetrics(BaseModel):
    """Tracks execution timelines."""

    started_at: datetime = Field(default_factory=datetime.utcnow)
    finished_at: datetime | None = Field(default=None)
    duration_seconds: float = Field(default=0.0)


class LatencyMetrics(BaseModel):
    """Sub-system response delays tracking logs."""

    provider_latency_seconds: float = Field(default=0.0, ge=0.0)
    database_latency_seconds: float = Field(default=0.0, ge=0.0)
    total_latency_seconds: float = Field(default=0.0, ge=0.0)


class ExecutionMetrics(BaseModel):
    """Consolidated performance profile metrics metadata."""

    tokens: TokenUsage = Field(default_factory=TokenUsage)
    latency: LatencyMetrics = Field(default_factory=LatencyMetrics)
