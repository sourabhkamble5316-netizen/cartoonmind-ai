"""Domain entities and value objects representing YouTube video and transcripts.

Provides framework-independent business structures with validation.
"""

from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ChannelId(BaseModel):
    """Value object representing a YouTube Channel ID."""

    model_config = ConfigDict(frozen=True)

    value: str = Field(min_length=1, max_length=128)


class VideoId(BaseModel):
    """Value object representing a YouTube Video ID."""

    model_config = ConfigDict(frozen=True)

    value: str = Field(min_length=1, max_length=128)


class TranscriptChunkId(BaseModel):
    """Value object representing a specific transcript chunk ID."""

    model_config = ConfigDict(frozen=True)

    value: str = Field(min_length=1, max_length=128)


class TimestampRange(BaseModel):
    """Value object representing a start and end boundary in seconds."""

    model_config = ConfigDict(frozen=True)

    start_seconds: float = Field(ge=0.0)
    end_seconds: float = Field(ge=0.0)

    @model_validator(mode="after")
    def validate_range(self) -> Self:
        """Enforces that end time is greater than or equal to start time."""
        if self.end_seconds < self.start_seconds:
            raise ValueError(
                f"End time ({self.end_seconds}s) cannot be "
                f"before start time ({self.start_seconds}s)"
            )
        return self


class Channel(BaseModel):
    """Domain model representing a YouTube Channel."""

    id: ChannelId
    title: str = Field(min_length=1, max_length=256)
    custom_url: str | None = Field(default=None)


class Video(BaseModel):
    """Domain model representing a YouTube video metadata."""

    id: VideoId
    channel_id: ChannelId
    title: str = Field(min_length=1, max_length=512)
    duration_seconds: int = Field(gt=0)
    view_count: int = Field(ge=0)
    published_at: datetime
    thumbnail_url: str = Field(min_length=1, max_length=1024)
    description: str = Field(default="")

    @property
    def duration_minutes(self) -> float:
        """Helper to convert duration into minutes."""
        return self.duration_seconds / 60.0


class TranscriptChunk(BaseModel):
    """Domain model representing a slice of transcript text with timestamp markers."""

    id: TranscriptChunkId
    video_id: VideoId
    text: str = Field(min_length=1)
    timestamps: TimestampRange


class Transcript(BaseModel):
    """Domain model consolidating all transcript chunks for a video."""

    video_id: VideoId
    chunks: list[TranscriptChunk]

    @field_validator("chunks")
    @classmethod
    def validate_chunks(cls, v: list[TranscriptChunk]) -> list[TranscriptChunk]:
        """Ensures the transcript contains chunks and belongs to the same video."""
        if not v:
            raise ValueError("Transcript must contain at least one chunk.")
        return v
