"""Embedding Cache.

Defines the IEmbeddingCache interface and MemoryEmbeddingCache TTL implementation.
"""

from abc import ABC, abstractmethod
from datetime import datetime, timedelta

import structlog

from cartoonmind.application.embedding.embedding_models import EmbeddingVector

logger = structlog.get_logger()


class IEmbeddingCache(ABC):
    """Abstract interface contract representing vector embedding caches."""

    @abstractmethod
    async def get(self, key: str) -> EmbeddingVector | None:
        """Loads a cached vector using a unique text hash checksum key.

        Args:
            key: Input text checksum lookup hash key.

        Returns:
            EmbeddingVector: Stored coordinates array, or None if missing/expired.
        """
        pass

    @abstractmethod
    async def set(self, key: str, value: EmbeddingVector, ttl_seconds: int) -> None:
        """Stores vector value under checksum key with a specified TTL.

        Args:
            key: Input text checksum lookup hash key.
            value: The EmbeddingVector to cache.
            ttl_seconds: Cache duration in seconds.
        """
        pass

    @abstractmethod
    async def invalidate(self, key: str) -> None:
        """Removes cache entries matching key.

        Args:
            key: Target hash key.
        """
        pass

    @abstractmethod
    async def clear(self) -> None:
        """Flushes all cached entries."""
        pass


class MemoryEmbeddingCache(IEmbeddingCache):
    """In-memory dictionary cache implementation for local testing."""

    def __init__(self) -> None:
        """Initializes internal structures."""
        self._store: dict[str, tuple[EmbeddingVector, datetime]] = {}

    async def get(self, key: str) -> EmbeddingVector | None:
        """Fetches stored vector coordinates if not expired.

        Args:
            key: Lookup hash key.

        Returns:
            EmbeddingVector: Cached coordinates or None.
        """
        if key not in self._store:
            return None

        val, expiry = self._store[key]
        if datetime.utcnow() > expiry:
            logger.debug("Embedding cache entry expired, purging", key=key)
            await self.invalidate(key)
            return None

        logger.debug("Embedding cache hit", key=key)
        return val

    async def set(self, key: str, value: EmbeddingVector, ttl_seconds: int) -> None:
        """Persists coordinates to in-memory store.

        Args:
            key: Input text checksum lookup hash key.
            value: Calculated coordinate weights.
            ttl_seconds: Timeout limits in seconds.
        """
        expiry = datetime.utcnow() + timedelta(seconds=ttl_seconds)
        self._store[key] = (value, expiry)
        logger.debug("Embedding cached", key=key, ttl=ttl_seconds)

    async def invalidate(self, key: str) -> None:
        """Removes key from store.

        Args:
            key: Target hash key.
        """
        if key in self._store:
            del self._store[key]
            logger.debug("Embedding cache entry invalidated", key=key)

    async def clear(self) -> None:
        """Flushes storage map."""
        self._store.clear()
        logger.info("Embedding memory cache cleared.")
