"""Memory Service Coordinator.

Implements the public entry point coordinating cache validation and
pipeline manager execution.
"""

from typing import Any

import structlog

from cartoonmind.application.common import time_execution
from cartoonmind.application.memory.memory_cache import IMemoryCache
from cartoonmind.application.memory.memory_manager import MemoryManager
from cartoonmind.application.memory.memory_models import (
    MemoryMetadata,
    MemoryQuery,
    MemoryResult,
    MemoryStatistics,
)

logger = structlog.get_logger()


class MemoryService:
    """Public service managing user context recall pipelines."""

    def __init__(
        self,
        manager: MemoryManager,
        cache: IMemoryCache,
    ) -> None:
        """Initializes with manager and cache helper dependencies.

        Args:
            manager: Memory pipeline manager.
            cache: Cache interface.
        """
        self.manager = manager
        self.cache = cache

    async def get_relevant_memories(self, query: MemoryQuery) -> MemoryResult:
        """Retrieves and processes memories based on query parameters.

        Args:
            query: Input memory query configurations.

        Returns:
            MemoryResult: Consolidated processed memories.
        """
        # Generate cache key lookup
        cache_key = f"mem_{query.session_id}_{query.query_text or ''}"

        # 1. Cache Check
        cached = await self.cache.get(cache_key)
        if cached:
            copied = cached.model_copy()
            copied.metadata.statistics.cache_hit = True
            return copied

        # 2. Execute pipeline manager with timing profile metrics
        with time_execution() as timing:
            memories, summary = await self.manager.retrieve_memories(query)

        # 3. Assemble statistical details
        stats = MemoryStatistics(
            total_candidates=len(memories),
            returned_candidates=len(memories),
            latency_seconds=timing["duration_seconds"],
            cache_hit=False,
        )

        traces: list[dict[str, Any]] = [
            {
                "stage": "memory_pipeline",
                "duration_seconds": timing["duration_seconds"],
                "action": (
                    "completed selector, retriever, ranker, summarizer, "
                    "and pruner steps"
                ),
            }
        ]

        meta = MemoryMetadata(
            query=query.query_text or "",
            statistics=stats,
            traces=traces,
        )

        result = MemoryResult(
            success=True,
            duration_seconds=timing["duration_seconds"],
            memories=memories,
            summary=summary,
            metadata=meta,
        )

        # 4. Cache Result (300 seconds default TTL)
        await self.cache.set(cache_key, result, ttl_seconds=300)

        return result
