"""Embedding Domain Models.

Defines Pydantic models for request envelopes, responses, metadata metrics,
and vector arrays.
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class EmbeddingVector(BaseModel):
    """Encapsulates a high-dimensional float vector array with utility checks."""

    values: list[float] = Field(
        description="Raw floating-point vector coordinates list."
    )

    @property
    def dimensions(self) -> int:
        """Returns the size count of the vector space."""
        return len(self.values)


class EmbeddingMetadata(BaseModel):
    """Tracks metadata and diagnostics for generated vectors."""

    provider: str = Field(min_length=1)
    model: str = Field(min_length=1)
    dimensions: int = Field(ge=1)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    cached: bool = Field(default=False)
    input_checksum: str = Field(min_length=1)
    latency_seconds: float | None = Field(default=None, ge=0.0)


class EmbeddingRequest(BaseModel):
    """Envelope wrapping query/document inputs to process."""

    texts: list[str] = Field(min_length=1)
    task_type: str = Field(default="retrieval")
    model_name: str | None = Field(default=None)
    dimensions: int | None = Field(default=None)
    extra_params: dict[str, Any] = Field(default_factory=dict)


class EmbeddingResponse(BaseModel):
    """Envelopes output vectors and generation statistics."""

    vectors: list[EmbeddingVector]
    metadata: EmbeddingMetadata
