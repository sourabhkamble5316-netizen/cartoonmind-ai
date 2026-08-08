"""Guardrails Cache.

Defines IGuardrailCache interface and MemoryGuardrailCache dict TTL implementation.
"""

from abc import ABC, abstractmethod
from datetime import datetime, timedelta

import structlog

from cartoonmind.application.guardrails.guardrails_models import GuardrailResult

logger = structlog.get_logger()


class IGuardrailCache(ABC):
    """Abstract interface contract governing safety checks caches."""

    @abstractmethod
    async def get(self, key: str) -> GuardrailResult | None:
        """Loads cached GuardrailResult.

        Args:
            key: Lookup hash key.

        Returns:
            GuardrailResult: Stored result, or None if expired.
        """
        pass

    @abstractmethod
    async def set(self, key: str, value: GuardrailResult, ttl_seconds: int) -> None:
        """Stores guardrail result in cache.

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


class MemoryGuardrailCache(IGuardrailCache):
    """In-memory cache implementation with expiration checks."""

    def __init__(self) -> None:
        """Initializes internal dictionary store."""
        self._store: dict[str, tuple[GuardrailResult, datetime]] = {}

    async def get(self, key: str) -> GuardrailResult | None:
        """Fetches stored result, purging if expired.

        Args:
            key: Lookup hash key.

        Returns:
            GuardrailResult: Cached result or None.
        """
        if key not in self._store:
            return None

        val, expiry = self._store[key]
        if datetime.utcnow() > expiry:
            logger.debug("Guardrails cache entry expired, purging", key=key)
            await self.invalidate(key)
            return None

        logger.debug("Guardrails cache hit triggered successfully", key=key)
        return val

    async def set(self, key: str, value: GuardrailResult, ttl_seconds: int) -> None:
        """Persists guardrail results under key hash.

        Args:
            key: Lookup key.
            value: Result payload.
            ttl_seconds: Expiration timeout.
        """
        expiry = datetime.utcnow() + timedelta(seconds=ttl_seconds)
        self._store[key] = (value, expiry)
        logger.debug("Guardrails result cached successfully", key=key, ttl=ttl_seconds)

    async def invalidate(self, key: str) -> None:
        """Removes key from store.

        Args:
            key: Target hash key.
        """
        if key in self._store:
            del self._store[key]
            logger.debug("Guardrails cache entry invalidated", key=key)

    async def clear(self) -> None:
        """Resets stored map."""
        self._store.clear()
        logger.info("Guardrails service local cache cleared.")
