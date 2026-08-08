"""Generator Service Coordinator.

Implements the public service coordinator managing cache checking and
response synthesis.
"""

import hashlib

import structlog

from cartoonmind.application.generator.generator_cache import IGeneratorCache
from cartoonmind.application.generator.generator_manager import GeneratorManager
from cartoonmind.application.generator.generator_models import (
    GenerationRequest,
    GeneratorResult,
)

logger = structlog.get_logger()


class GeneratorService:
    """Public coordinator managing final answers synthesis cached results."""

    def __init__(self, manager: GeneratorManager, cache: IGeneratorCache) -> None:
        """Initializes dependencies.

        Args:
            manager: Pipeline execution manager.
            cache: Cache interface.
        """
        self.manager = manager
        self.cache = cache

    async def generate_response(self, request: GenerationRequest) -> GeneratorResult:
        """Synthesizes response, executing cache checks and pipelines.

        Args:
            request: Input generation context settings.

        Returns:
            GeneratorResult: Output model answer.
        """
        # Formulate cache key based on query hash checksum
        query_hash = hashlib.sha256(request.query.encode("utf-8")).hexdigest()
        cache_key = f"gen_{query_hash}"

        # 1. Cache check lookup
        cached = await self.cache.get(cache_key)
        if cached:
            copied = cached.model_copy()
            copied.metadata.statistics.cache_hit = True
            return copied

        # 2. Call manager pipeline to generate response
        result = await self.manager.generate_response(request)

        # 3. Cache result (300 seconds default TTL)
        await self.cache.set(cache_key, result, ttl_seconds=300)

        return result
