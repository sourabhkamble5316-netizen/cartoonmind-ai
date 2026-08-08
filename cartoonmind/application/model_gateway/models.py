"""Model Gateway Data Structures.

Defines Pydantic models for requests, responses, token accounting statistics,
and gateway configurations.
"""

from typing import Any

from pydantic import BaseModel, Field

from cartoonmind.application.common import TokenUsage as TokenUsage
from cartoonmind.domain.models import ConversationMessage

__all__ = ["LLMRequest", "LLMResponse", "TokenUsage"]


class LLMRequest(BaseModel):
    """Standardized request envelope passed into LLM providers."""

    messages: list[ConversationMessage]
    model_name: str = Field(min_length=1)
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    max_output_tokens: int | None = Field(default=None, ge=1)
    json_mode: bool = Field(default=False)
    timeout_seconds: float = Field(default=30.0, ge=1.0)
    cache_ttl_seconds: int | None = Field(default=None, ge=1)
    top_p: float | None = Field(default=None, ge=0.0, le=1.0)
    top_k: int | None = Field(default=None, ge=1)
    tools: list[Any] | None = Field(default=None)
    tool_config: Any | None = Field(default=None)


class LLMResponse(BaseModel):
    """Standardized response envelope returned by LLM providers."""

    content: str
    model_name: str
    provider_name: str
    usage: TokenUsage
    cached: bool = Field(default=False)
    raw_response: Any | None = Field(default=None)
