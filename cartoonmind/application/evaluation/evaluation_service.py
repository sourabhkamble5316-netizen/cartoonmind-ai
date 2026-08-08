"""Evaluation Service Coordinator.

Implements the public application entry point managing caching and accuracy checks.
"""

import hashlib

import structlog

from cartoonmind.application.evaluation.evaluation_cache import IEvaluationCache
from cartoonmind.application.evaluation.evaluation_manager import EvaluationManager
from cartoonmind.application.evaluation.evaluation_models import (
    EvaluationRequest,
    EvaluationResult,
)

logger = structlog.get_logger()


class EvaluationService:
    """Public coordinator managing RAG performance caching and verification runs."""

    def __init__(self, manager: EvaluationManager, cache: IEvaluationCache) -> None:
        """Initializes dependencies.

        Args:
            manager: Pipeline execution manager.
            cache: Cache interface.
        """
        self.manager = manager
        self.cache = cache

    async def evaluate_run(self, request: EvaluationRequest) -> EvaluationResult:
        """Runs RAG evaluation pipeline with cache validation rules.

        Args:
            request: Active validation parameters.

        Returns:
            EvaluationResult: Safety validation result outcomes.
        """
        # Formulate cache lookup key using hashes of query + answer
        text_combo = f"{request.query}_{request.answer}"
        combo_hash = hashlib.sha256(text_combo.encode("utf-8")).hexdigest()
        cache_key = f"evl_{combo_hash}"

        # 1. Cache lookup
        cached = await self.cache.get(cache_key)
        if cached:
            copied = cached.model_copy()
            copied.metadata.statistics.cache_hit = True
            return copied

        # 2. Execute manager validation pipeline
        result = await self.manager.evaluate_run(request)

        # 3. Save outcome in cache (300 seconds default TTL)
        await self.cache.set(cache_key, result, ttl_seconds=300)

        return result
