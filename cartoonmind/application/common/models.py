"""Shared Application Request Models.

Defines Pydantic structures representing HTTP metadata and responses.
"""

from typing import Any

from pydantic import BaseModel, Field


class RequestMetadata(BaseModel):
    """Envelopes client properties passed from API gateways routes."""

    user_id: str | None = Field(default=None, min_length=1)
    session_id: str | None = Field(default=None, min_length=1)
    client_ip: str | None = Field(default=None, min_length=1)
    extra: dict[str, Any] = Field(default_factory=dict)


class ResponseMetadata(BaseModel):
    """Standardized metadata headers returned inside output envelopes."""

    request_id: str = Field(min_length=1)
    correlation_id: str = Field(min_length=1)
    latency_seconds: float = Field(default=0.0, ge=0.0)
    tokens_used: int | None = Field(default=None, ge=0)
