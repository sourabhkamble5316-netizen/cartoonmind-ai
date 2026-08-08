"""Application Base Results.

Defines the ApplicationResult base class that all subsystem outputs inherit from
to ensure consistent tracking of latencies, requests, and profiling logs.
"""

from typing import Any

from pydantic import BaseModel, Field


class ApplicationResult(BaseModel):
    """Base model output for all CartoonMind AI subsystem results."""

    success: bool = Field(default=True)
    request_id: str | None = Field(default=None)
    duration_seconds: float = Field(default=0.0, ge=0.0)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    metadata: Any = Field(default_factory=dict)
    trace: list[Any] = Field(default_factory=list)
