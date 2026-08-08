"""Retrieval Cache.

Defines the IRetrievalCache interface and MemoryRetrievalCache TTL implementation.
"""

import hashlib
import json
from abc import ABC, abstractmethod
from datetime import datetime, timedelta

import structlog

from cartoonmind.application.retrieval.filters import MetadataFilterCriteria
from cartoonmind.application.retrieval.retrieval_models import RetrievalResult

logger = structlog.get_logger()


class IRetrievalCache(ABC):
    """Abstract interface contract representing search cache providers."""

    @abstractmethod
    async def get(self, key: str) -> RetrievalResult | None:
        """Loads a cached RetrievalResult.

        Args:
            key: Lookup hash key.

        Returns:
            RetrievalResult: Cached result, or None if missing/expired.
        """
        pass

    @abstractmethod
    async def set(self, key: str, value: RetrievalResult, ttl_seconds: int) -> None:
        """Stores retrieval result in cache.

        Args:
            key: Lookup hash key.
            value: The RetrievalResult to store.
            ttl_seconds: Cache duration in seconds.
        """
        pass

    @abstractmethod
    async def invalidate(self, key: str) -> None:
        """Deletes cache entry matching key.

        Args:
            key: Target hash key.
        """
        pass

    @abstractmethod
    async def clear(self) -> None:
        """Flushes all stored cache entries."""
        pass

    def generate_key(
        self, query: str, filters: MetadataFilterCriteria, strategy: str
    ) -> str:
        """Generates a unique lookup key from query, filters, and strategy.

        Args:
            query: Input prompt query.
            filters: Target metadata filters.
            strategy: Search strategy type string.

        Returns:
            str: Lookup checksum hash.
        """
        payload = {
            "query": query,
            "filters": filters.model_dump(),
            "strategy": strategy,
        }
        serialized = json.dumps(payload, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


class MemoryRetrievalCache(IRetrievalCache):
    """In-memory dictionary cache implementation for local testing."""

    def __init__(self) -> None:
        """Initializes internal dictionary store."""
        self._store: dict[str, tuple[RetrievalResult, datetime]] = {}

    async def get(self, key: str) -> RetrievalResult | None:
        """Fetches stored result, purging if expired.

        Args:
            key: Lookup hash key.

        Returns:
            RetrievalResult: Cached result or None.
        """
        if key not in self._store:
            return None

        val, expiry = self._store[key]
        if datetime.utcnow() > expiry:
            logger.debug("Retrieval cache entry expired, purging", key=key)
            await self.invalidate(key)
            return None

        logger.debug("Retrieval cache hit triggered successfully", key=key)
        return val

    async def set(self, key: str, value: RetrievalResult, ttl_seconds: int) -> None:
        """Persists retrieval results under checksum key.

        Args:
            key: Lookup hash key.
            value: Search results payload.
            ttl_seconds: Storage timeout duration in seconds.
        """
        expiry = datetime.utcnow() + timedelta(seconds=ttl_seconds)
        self._store[key] = (value, expiry)
        logger.debug("Retrieval result cached successfully", key=key, ttl=ttl_seconds)

    async def invalidate(self, key: str) -> None:
        """Removes key from store.

        Args:
            key: Target hash key.
        """
        if key in self._store:
            del self._store[key]
            logger.debug("Retrieval cache entry invalidated", key=key)

    async def clear(self) -> None:
        """Resets stored map."""
        self._store.clear()
        logger.info("Retrieval memory cache cleared.")
