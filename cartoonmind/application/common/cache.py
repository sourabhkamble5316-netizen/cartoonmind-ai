"""Caching Abstractions.

Defines parameters representing caching TTL limits, policies, and cache entry wrappers.
"""

from datetime import datetime, timedelta
from typing import Any

from pydantic import BaseModel, Field


class CachePolicy(BaseModel):
    """Caching settings governing read/write overrides."""

    ttl_seconds: int = Field(default=300, ge=1)
    bypass: bool = Field(default=False)


class TTLConfig(BaseModel):
    """Configurations mappings for TTL limits policies."""

    default_ttl: int = Field(default=300, ge=1)
    custom_ttls: dict[str, int] = Field(default_factory=dict)


class CacheEntry(BaseModel):
    """Envelopes cached payloads with associated expiry timestamps."""

    value: Any
    expiry: datetime

    @property
    def is_expired(self) -> bool:
        """Determines if the entry timestamp is older than UTC now."""
        return datetime.utcnow() > self.expiry

    @classmethod
    def create(cls, value: Any, ttl_seconds: int) -> "CacheEntry":
        """Instantiates a new CacheEntry wrapper.

        Args:
            value: Result payload to store.
            ttl_seconds: Time-to-Live settings.

        Returns:
            CacheEntry: Cache entry metadata wrapper instance.
        """
        expiry = datetime.utcnow() + timedelta(seconds=ttl_seconds)
        return cls(value=value, expiry=expiry)
