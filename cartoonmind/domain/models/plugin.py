"""Domain entities and enums representing Plugin configurations.

Defines structural models for registry managers.
"""

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class PluginStatus(StrEnum):
    """Supported plugin registry state statuses."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    FAILED = "failed"


class PluginType(StrEnum):
    """Supported plugin registry operational categories."""

    INGESTION = "ingestion"
    RETRIEVAL = "retrieval"
    LLM = "llm"
    RECOMMENDATION = "recommendation"
    EVALUATION = "evaluation"


class Plugin(BaseModel):
    """Domain model tracking active plugin registry metadata."""

    id: str = Field(min_length=1, max_length=128)
    name: str = Field(min_length=1, max_length=256)
    type: PluginType
    status: PluginStatus = Field(default=PluginStatus.INACTIVE)
    config: dict[str, Any] = Field(default_factory=dict)
