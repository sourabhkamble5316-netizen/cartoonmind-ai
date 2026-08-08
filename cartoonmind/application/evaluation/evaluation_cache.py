"""Evaluation Cache.

Defines IEvaluationCache interface and MemoryEvaluationCache dict TTL implementation.
"""

from abc import ABC, abstractmethod
from datetime import datetime, timedelta

import structlog

from cartoonmind.application.evaluation.evaluation_models import EvaluationResult

logger = structlog.get_logger()


class IEvaluationCache(ABC):
    """Abstract interface contract governing evaluation caches."""

    @abstractmethod
    async def get(self, key: str) -> EvaluationResult | None:
        """Loads cached EvaluationResult.

        Args:
            key: Lookup hash key.

        Returns:
            EvaluationResult: Stored result, or None if expired.
        """
        pass

    @abstractmethod
    async def set(self, key: str, value: EvaluationResult, ttl_seconds: int) -> None:
        """Stores evaluation result in cache.

        Args:
            key: Lookup key.
            value: Result payload.
            ttl_seconds: TTL timeout.
        """
        pass

    @abstractmethod
    async def invalidate(self, key: str) -> None:
        """Removes key from cache.

        Args:
            key: Target hash key.
        """
        pass

    @abstractmethod
    async def clear(self) -> None:
        """Flushes all cached records."""
        pass


class MemoryEvaluationCache(IEvaluationCache):
    """In-memory cache implementation with expiration checks."""

    def __init__(self) -> None:
        """Initializes internal dictionary store."""
        self._store: dict[str, tuple[EvaluationResult, datetime]] = {}

    async def get(self, key: str) -> EvaluationResult | None:
        """Fetches stored result, purging if expired.

        Args:
            key: Lookup hash key.

        Returns:
            EvaluationResult: Cached result or None.
        """
        if key not in self._store:
            return None

        val, expiry = self._store[key]
        if datetime.utcnow() > expiry:
            logger.debug("Evaluation cache entry expired, purging", key=key)
            await self.invalidate(key)
            return None

        logger.debug("Evaluation cache hit triggered successfully", key=key)
        return val

    async def set(self, key: str, value: EvaluationResult, ttl_seconds: int) -> None:
        """Persists evaluation results under key hash.

        Args:
            key: Lookup key.
            value: Result payload.
            ttl_seconds: Expiration timeout.
        """
        expiry = datetime.utcnow() + timedelta(seconds=ttl_seconds)
        self._store[key] = (value, expiry)
        logger.debug("Evaluation result cached successfully", key=key, ttl=ttl_seconds)

    async def invalidate(self, key: str) -> None:
        """Removes key from store.

        Args:
            key: Target hash key.
        """
        if key in self._store:
            del self._store[key]
            logger.debug("Evaluation cache entry invalidated", key=key)

    async def clear(self) -> None:
        """Resets stored map."""
        self._store.clear()
        logger.info("Evaluation service local cache cleared.")
