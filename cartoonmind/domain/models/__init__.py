"""Domain entities package index.

Exposes clean domain models, enums, and value objects representing the
core business logic parameters of CartoonMind AI.
"""

from cartoonmind.domain.models.agent import (
    AgentExecution,
    AgentStatus,
    CorrelationId,
    RequestId,
    RuntimeState,
)
from cartoonmind.domain.models.conversation import (
    Conversation,
    ConversationMessage,
    ConversationRole,
    MemoryRecord,
    MemoryType,
    UserPreference,
)
from cartoonmind.domain.models.evaluation import EvaluationResult
from cartoonmind.domain.models.plugin import Plugin, PluginStatus, PluginType
from cartoonmind.domain.models.recommendation import Recommendation
from cartoonmind.domain.models.search import (
    Citation,
    RetrievalContext,
    RetrievalType,
    Score,
    SearchQuery,
    SearchResult,
    SearchType,
)
from cartoonmind.domain.models.video import (
    Channel,
    ChannelId,
    TimestampRange,
    Transcript,
    TranscriptChunk,
    TranscriptChunkId,
    Video,
    VideoId,
)

__all__ = [
    # Video & Transcript
    "ChannelId",
    "VideoId",
    "TranscriptChunkId",
    "TimestampRange",
    "Channel",
    "Video",
    "TranscriptChunk",
    "Transcript",
    # Search
    "SearchType",
    "RetrievalType",
    "Score",
    "SearchQuery",
    "SearchResult",
    "Citation",
    "RetrievalContext",
    # Recommendation
    "Recommendation",
    # Conversation & Memory
    "ConversationRole",
    "MemoryType",
    "ConversationMessage",
    "Conversation",
    "UserPreference",
    "MemoryRecord",
    # Agent Tracing
    "AgentStatus",
    "CorrelationId",
    "RequestId",
    "AgentExecution",
    "RuntimeState",
    # Evaluation
    "EvaluationResult",
    # Plugins
    "Plugin",
    "PluginStatus",
    "PluginType",
]
