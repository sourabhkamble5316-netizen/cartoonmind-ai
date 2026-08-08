"""Domain search models, enums, and value objects.

Defines framework-independent business rules for hybrid search.
"""

from datetime import datetime
from enum import StrEnum
from typing import Any, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from cartoonmind.domain.models.video import (
    TimestampRange,
    TranscriptChunk,
    TranscriptChunkId,
    Video,
    VideoId,
)


class SearchType(StrEnum):
    """Supported query routing search types."""

    HYBRID = "hybrid"
    SEMANTIC = "semantic"
    KEYWORD = "keyword"
    METADATA = "metadata"


class RetrievalType(StrEnum):
    """Supported retrieval source types."""

    VECTOR = "vector"
    BM25 = "bm25"
    SQL = "sql"


class Score(BaseModel):
    """Value object representing a normalized matching confidence score."""

    model_config = ConfigDict(frozen=True)

    value: float = Field(ge=0.0, le=1.0)


class SearchQuery(BaseModel):
    """Domain model representing a natural language search query."""

    text: str = Field(min_length=1)
    type: SearchType = Field(default=SearchType.HYBRID)
    filters: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_filters(self) -> Self:
        """Validates filter ranges where specified in search constraints."""
        view_min = self.filters.get("views_min")
        if view_min is not None and (not isinstance(view_min, int) or view_min < 0):
            raise ValueError("views_min filter must be a non-negative integer.")

        duration_max = self.filters.get("duration_max_seconds")
        if duration_max is not None and (
            not isinstance(duration_max, int) or duration_max <= 0
        ):
            raise ValueError("duration_max_seconds must be a positive integer.")

        return self


class SearchResult(BaseModel):
    """Domain model representing a single hit from the hybrid search engine."""

    video: Video
    score: Score
    matched_chunks: list[TranscriptChunk] = Field(default_factory=list)


class Citation(BaseModel):
    """Domain model representing context citations referencing source segments."""

    chunk_id: TranscriptChunkId
    video_id: VideoId
    timestamps: TimestampRange
    text_snippet: str = Field(min_length=1)


class RetrievalContext(BaseModel):
    """Domain model representing full retrieval context sent to the LLM."""

    results: list[SearchResult]
    citations: list[Citation]
    retrieved_at: datetime = Field(default_factory=datetime.utcnow)
