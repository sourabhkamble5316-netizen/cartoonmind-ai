"""Guardrails Service Coordinator.

Implements the public service coordinator managing cache checking and
safety evaluations.
"""

import hashlib

import structlog

from cartoonmind.application.guardrails.guardrails_cache import IGuardrailCache
from cartoonmind.application.guardrails.guardrails_manager import GuardrailManager
from cartoonmind.application.guardrails.guardrails_models import (
    GuardrailRequest,
    GuardrailResult,
)

logger = structlog.get_logger()


class GuardrailService:
    """Public coordinator managing user query safety and domain classification
    checks.
    """

    def __init__(self, manager: GuardrailManager, cache: IGuardrailCache) -> None:
        """Initializes service dependencies.

        Args:
            manager: Pipeline execution manager.
            cache: Cache interface.
        """
        self.manager = manager
        self.cache = cache

    async def validate_request(self, request: GuardrailRequest) -> GuardrailResult:
        """Runs safety check pipeline with cache validation rules.

        Args:
            request: Active validation parameters.

        Returns:
            GuardrailResult: Safety validation result outcomes.
        """
        # Formulate cache lookup key using query text hash + stage context
        text_hash = hashlib.sha256(request.text.encode("utf-8")).hexdigest()
        cache_key = f"grd_{text_hash}_{request.stage}"

        # 1. Cache lookup
        cached = await self.cache.get(cache_key)
        if cached:
            copied = cached.model_copy()
            copied.metadata.statistics.cache_hit = True
            return copied

        # 2. Execute manager validation pipeline
        result = await self.manager.check_rules(request)

        # 3. Save outcome in cache (300 seconds default TTL)
        await self.cache.set(cache_key, result, ttl_seconds=300)

        return result
