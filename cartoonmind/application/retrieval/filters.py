"""Metadata Filtering Models.

Defines Pydantic filters used to constrain search candidates inside database queries.
"""

from typing import Any

from pydantic import BaseModel, Field

from cartoonmind.application.common import DEFAULT_TOP_K, MAX_TOP_K


class MetadataFilterCriteria(BaseModel):
    """Filter criteria mapped from search requests to select video scopes."""

    views_min: int | None = Field(default=None, ge=0)
    views_max: int | None = Field(default=None, ge=0)
    duration_min_seconds: int | None = Field(default=None, ge=0)
    duration_max_seconds: int | None = Field(default=None, ge=0)
    language: str | None = Field(default=None, min_length=1)
    channel_id: str | None = Field(default=None, min_length=1)
    cartoon_name: str | None = Field(default=None, min_length=1)
    top_k: int = Field(default=DEFAULT_TOP_K, ge=1, le=MAX_TOP_K)

    # Added extended filters
    video_id: str | None = Field(default=None, min_length=1)
    episode: str | None = Field(default=None, min_length=1)
    views: int | None = Field(default=None, ge=0)
    duration: int | None = Field(default=None, ge=0)
    tags: list[str] | None = Field(default=None)
    upload_date: str | None = Field(default=None)
    custom_metadata: dict[str, Any] | None = Field(default=None)

    def to_chroma_filter(self) -> dict[str, Any] | None:
        """Translates Pydantic criteria to a native ChromaDB metadata filter dict."""
        conditions: list[dict[str, Any]] = []

        if self.channel_id:
            conditions.append({"channel_id": {"$eq": self.channel_id}})
        if self.video_id:
            conditions.append({"video_id": {"$eq": self.video_id}})
        if self.cartoon_name:
            conditions.append({"cartoon_name": {"$eq": self.cartoon_name}})
        if self.episode:
            conditions.append({"episode": {"$eq": self.episode}})
        if self.language:
            conditions.append({"language": {"$eq": self.language}})
        if self.views is not None:
            conditions.append({"views": {"$eq": self.views}})
        if self.views_min is not None:
            conditions.append({"views": {"$gte": self.views_min}})
        if self.views_max is not None:
            conditions.append({"views": {"$lte": self.views_max}})
        if self.duration is not None:
            conditions.append({"duration": {"$eq": self.duration}})
        if self.duration_min_seconds is not None:
            conditions.append({"duration": {"$gte": self.duration_min_seconds}})
        if self.duration_max_seconds is not None:
            conditions.append({"duration": {"$lte": self.duration_max_seconds}})
        if self.upload_date:
            conditions.append({"upload_date": {"$eq": self.upload_date}})
        if self.tags:
            # We match tags using $in (checking if document tags matches criteria)
            conditions.append({"tags": {"$in": self.tags}})

        if self.custom_metadata:
            for k, v in self.custom_metadata.items():
                conditions.append({k: {"$eq": v}})

        if not conditions:
            return None
        if len(conditions) == 1:
            return conditions[0]
        return {"$and": conditions}
