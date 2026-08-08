"""Memory Domain Models.

Defines Pydantic models representing individual memories, aggregated collections,
session summaries, search queries, and service result envelopes.
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from cartoonmind.application.common import ApplicationResult


class MemoryQuery(BaseModel):
    """Query schema passed to retrieve memories from active stores."""

    user_id: str | None = Field(default=None, min_length=1)
    session_id: str = Field(min_length=1)
    query_text: str | None = Field(default=None)
    memory_types: list[str] = Field(default_factory=list)
    top_k: int = Field(default=5, ge=1)
    metadata_filters: dict[str, Any] = Field(default_factory=dict)


class MemoryItem(BaseModel):
    """An individual memory record stored in conversational or semantic memory."""

    memory_id: str = Field(min_length=1)
    session_id: str = Field(min_length=1)
    user_id: str | None = Field(default=None)
    memory_type: str = Field(
        description=("Type of memory (e.g. working, short_term, semantic, preference).")
    )
    content: str = Field(min_length=1)
    importance: float = Field(default=1.0, ge=0.0, le=1.0)
    relevance: float = Field(default=1.0, ge=0.0, le=1.0)
    recency: float = Field(default=1.0, ge=0.0, le=1.0)
    composite_score: float = Field(default=1.0, ge=0.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = Field(default_factory=dict)


class MemoryCollection(BaseModel):
    """Envelopes a list of individual memory items."""

    items: list[MemoryItem] = Field(default_factory=list)

    @property
    def total_count(self) -> int:
        """Returns size count of the list."""
        return len(self.items)


class MemorySummary(BaseModel):
    """Aggregated summary of short-term chat histories."""

    summary_text: str = Field(min_length=1)
    token_usage_estimate: int = Field(default=0, ge=0)
    last_updated_at: datetime = Field(default_factory=datetime.utcnow)


class MemoryStatistics(BaseModel):
    """Statistical logs tracking memory retrieval latency."""

    total_candidates: int = Field(default=0)
    returned_candidates: int = Field(default=0)
    latency_seconds: float = Field(default=0.0)
    cache_hit: bool = Field(default=False)


class MemoryMetadata(BaseModel):
    """Metadata details tracking memory pipeline execution."""

    query: str = Field(default="")
    statistics: MemoryStatistics
    traces: list[dict[str, Any]] = Field(default_factory=list)


class MemoryResult(ApplicationResult):
    """Final output object returned by the Memory Service."""

    memories: list[MemoryItem] = Field(default_factory=list)
    summary: MemorySummary | None = Field(default=None)
    metadata: MemoryMetadata
