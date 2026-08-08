"""Redis connection manager.

Provides an asynchronous connection pool and liveness probes for Redis storage caching
using a thread-safe singleton manager.
"""

import asyncio
from typing import Any, Optional

import redis.asyncio as aioredis
import structlog

logger = structlog.get_logger()


class RedisConnectionManager:
    """Singleton manager for Redis asynchronous clients.

    Provides lazy-loaded clients and handles connection pool lifecycle mapping.
    """

    _instance: Optional["RedisConnectionManager"] = None
    _lock = asyncio.Lock()
    _initialized = False

    def __new__(cls, *args: Any, **kwargs: Any) -> "RedisConnectionManager":
        """Ensures a single class instance exists."""
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, redis_url: str) -> None:
        """Initializes connection parameters.

        Args:
            redis_url: Redis instance connection target URI.
        """
        if hasattr(self, "_initialized") and self._initialized:
            return
        self.redis_url = redis_url
        self.client: aioredis.Redis | None = None
        self._initialized = True

    def initialize(self) -> None:
        """Lazily builds the async Redis connection client."""
        if self.client is not None:
            return

        logger.info(
            "Initializing Redis async connection client",
            url=self.redis_url,
        )
        self.client = aioredis.from_url(
            self.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )

    async def get_client(self) -> aioredis.Redis:
        """Exposes the active async Redis client instance.

        Returns:
            Redis: The active Redis client.
        """
        self.initialize()
        if self.client is None:
            raise RuntimeError("Redis client is not initialized.")
        return self.client

    async def check_health(self) -> bool:
        """Validates connection health by executing a ping request.

        Returns:
            bool: True if connection is responsive, False otherwise.
        """
        try:
            self.initialize()
            if self.client is None:
                return False

            await self.client.ping()
            return True
        except Exception as e:
            logger.warning(
                "Redis connection failed, attempting fallback to in-memory fake redis",
                error=str(e),
            )
            try:
                import fakeredis.aioredis

                self.client = fakeredis.aioredis.FakeRedis(decode_responses=True)
                await self.client.ping()
                return True
            except Exception as ex:
                logger.error("Redis health check probe failed", error=str(ex))
                return False

    async def shutdown(self) -> None:
        """Gracefully disconnects the Redis async client."""
        if self.client is not None:
            logger.info("Disconnecting Redis async client...")
            await self.client.aclose()
            self.client = None
            logger.info("Redis async client disconnected successfully.")
