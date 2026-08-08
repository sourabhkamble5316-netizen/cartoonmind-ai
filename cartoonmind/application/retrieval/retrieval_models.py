"""Retrieval Domain Models.

Defines Pydantic models mapping search candidates, statistical logs,
fusion ranks, and final retrieved contexts.
"""

from typing import Any

from pydantic import BaseModel, Field

from cartoonmind.application.common import ApplicationResult
from cartoonmind.domain.models import TranscriptChunk, Video


class RetrievalCandidate(BaseModel):
    """A search result candidate generated from a specific retrieval strategy."""

    video: Video
    chunk: TranscriptChunk | None = Field(default=None)
    retrieval_source: str = Field(
        description="Source engine of the candidate (e.g. dense, sparse, metadata)."
    )
    original_score: float = Field(default=0.0)
    normalized_score: float = Field(default=0.0)
    rrf_score: float = Field(default=0.0)
    rank: int = Field(default=0)
    metadata: dict[str, Any] = Field(default_factory=dict)


class RetrievalStatistics(BaseModel):
    """Calculated statistics of the retrieval process."""

    total_candidates: int = Field(default=0)
    dense_candidates: int = Field(default=0)
    sparse_candidates: int = Field(default=0)
    latency_seconds: float = Field(default=0.0)
    cache_hit: bool = Field(default=False)


class RetrievalTrace(BaseModel):
    """Trace logs tracking stage timing within the retrieval pipelines."""

    stage: str = Field(min_length=1)
    duration_seconds: float = Field(default=0.0)
    action: str = Field(min_length=1)


class RetrievalMetadata(BaseModel):
    """Aggregated metadata metrics logs for a search operation."""

    query: str = Field(min_length=1)
    statistics: RetrievalStatistics
    traces: list[RetrievalTrace] = Field(default_factory=list)


class RetrievalResult(ApplicationResult):
    """Final output object returned by the Retrieval Service containing results."""

    candidates: list[RetrievalCandidate]
    metadata: RetrievalMetadata
