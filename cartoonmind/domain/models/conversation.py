"""Domain entities and enums representing conversation history and memory.

Defines conversational state boundaries.
"""

from datetime import datetime
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, Field, model_validator

from cartoonmind.domain.models.video import ChannelId


class ConversationRole(StrEnum):
    """Dialogue actor roles."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class MemoryType(StrEnum):
    """Dialogue memory categories."""

    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"
    SEMANTIC = "semantic"


class ConversationMessage(BaseModel):
    """Domain model representing a single dialogue message."""

    role: ConversationRole
    content: str = Field(min_length=1)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Conversation(BaseModel):
    """Domain model representing a chat dialogue thread."""

    id: str = Field(min_length=1, max_length=128)
    messages: list[ConversationMessage] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def add_message(self, role: ConversationRole, content: str) -> None:
        """Helper method to append new message and update state timestamp."""
        self.messages.append(
            ConversationMessage(role=role, content=content, timestamp=datetime.utcnow())
        )
        self.updated_at = datetime.utcnow()


class UserPreference(BaseModel):
    """Domain model representing user search preferences."""

    favorite_channels: list[ChannelId] = Field(default_factory=list)
    preferred_duration_max_seconds: int | None = Field(default=None, gt=0)
    preferred_duration_min_seconds: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_duration_boundaries(self) -> Self:
        """Enforces that min duration preference is below max duration."""
        min_d = self.preferred_duration_min_seconds
        max_d = self.preferred_duration_max_seconds

        if min_d is not None and max_d is not None and min_d > max_d:
            raise ValueError(
                f"Min duration ({min_d}s) cannot exceed max duration ({max_d}s)"
            )
        return self


class MemoryRecord(BaseModel):
    """Domain model representing a context memory record."""

    id: str = Field(min_length=1, max_length=128)
    conversation_id: str = Field(min_length=1, max_length=128)
    key: str = Field(min_length=1, max_length=256)
    value: str = Field(min_length=1)
    type: MemoryType
    created_at: datetime = Field(default_factory=datetime.utcnow)
