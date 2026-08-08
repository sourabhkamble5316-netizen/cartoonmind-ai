"""Pagination request and response models wrapper.

Defines standard properties for query results slicing metadata.
"""

from pydantic import BaseModel, Field


class PaginationRequest(BaseModel):
    """Query parameters limiting result scopes."""

    page: int = Field(default=1, ge=1, description="Current page offset index.")
    page_size: int = Field(default=10, ge=1, le=100, description="Results count limit.")


class PaginationMetadata(BaseModel):
    """Pagination tracking parameters returned with the list payload."""

    page: int = Field(..., description="Current page index.")
    page_size: int = Field(..., description="Current results limit count.")
    total: int = Field(..., description="Grand total matching items count.")
    total_pages: int = Field(..., description="Grand total pages count.")
    has_next: bool = Field(..., description="True if next page is available.")


class PaginatedResponse[T](BaseModel):
    """Standard generic envelope packaging list data and pagination trackers."""

    items: list[T] = Field(..., description="List of items.")
    pagination: PaginationMetadata = Field(..., description="Pagination metadata.")
