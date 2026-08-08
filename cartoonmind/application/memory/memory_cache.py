"""Memory Cache.

Defines IMemoryCache interface and MemoryMemoryCache dictionary TTL implementation.
"""

from abc import ABC, abstractmethod
from datetime import datetime, timedelta

import structlog

from cartoonmind.application.memory.memory_models import MemoryResult

logger = structlog.get_logger()


class IMemoryCache(ABC):
    """Abstract interface contract governing memory caches."""

    @abstractmethod
    async def get(self, key: str) -> MemoryResult | None:
        """Loads a cached MemoryResult.

        Args:
            key: Lookup hash key.

        Returns:
            MemoryResult: Stored result, or None if expired.
        """
        pass

    @abstractmethod
    async def set(self, key: str, value: MemoryResult, ttl_seconds: int) -> None:
        """Stores memory result in cache with TTL.

        Args:
            key: Lookup hash key.
            value: The MemoryResult value.
            ttl_seconds: Storage timeout interval in seconds.
        """
        pass

    @abstractmethod
    async def invalidate(self, key: str) -> None:
        """Deletes cache matching key.

        Args:
            key: Target hash key.
        """
        pass

    @abstractmethod
    async def clear(self) -> None:
        """Flushes all cached records."""
        pass


class MemoryMemoryCache(IMemoryCache):
    """In-memory cache implementation with expiration checks."""

    def __init__(self) -> None:
        """Initializes internal dictionary store."""
        self._store: dict[str, tuple[MemoryResult, datetime]] = {}

    async def get(self, key: str) -> MemoryResult | None:
        """Fetches stored result, purging if expired.

        Args:
            key: Lookup hash key.

        Returns:
            MemoryResult: Cached result or None.
        """
        if key not in self._store:
            return None

        val, expiry = self._store[key]
        if datetime.utcnow() > expiry:
            logger.debug("Memory cache entry expired, purging", key=key)
            await self.invalidate(key)
            return None

        logger.debug("Memory cache hit triggered successfully", key=key)
        return val

    async def set(self, key: str, value: MemoryResult, ttl_seconds: int) -> None:
        """Persists memory results under key hash.

        Args:
            key: Lookup key.
            value: Result payload.
            ttl_seconds: Expiration timeout.
        """
        expiry = datetime.utcnow() + timedelta(seconds=ttl_seconds)
        self._store[key] = (value, expiry)
        logger.debug("Memory result cached successfully", key=key, ttl=ttl_seconds)

    async def invalidate(self, key: str) -> None:
        """Removes key from store.

        Args:
            key: Target hash key.
        """
        if key in self._store:
            del self._store[key]
            logger.debug("Memory cache entry invalidated", key=key)

    async def clear(self) -> None:
        """Resets stored map."""
        self._store.clear()
        logger.info("Memory service local cache cleared.")
