"""AI Runtime Execution Context.

Defines the immutable execution context containing request parameters, session history,
user profiles, and config snapshots.
"""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from cartoonmind.domain.models import (
    Conversation,
    CorrelationId,
    RequestId,
    UserPreference,
)


class RuntimeContext(BaseModel):
    """Immutable execution context capturing request scopes.

    Instantiated at request boundary.
    """

    model_config = ConfigDict(frozen=True)

    request_id: RequestId
    correlation_id: CorrelationId
    user_query: str = Field(min_length=1)
    conversation: Conversation
    user_preferences: UserPreference
    developer_mode: bool = Field(default=False)
    configuration_snapshot: dict[str, Any] = Field(default_factory=dict)
    request_metadata: dict[str, Any] = Field(default_factory=dict)
