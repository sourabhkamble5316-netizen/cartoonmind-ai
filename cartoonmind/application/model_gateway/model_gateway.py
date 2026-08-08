"""Model Gateway orchestrator client.

Coordinates model routing configuration, provider execution, caching lookup,
rate limit verification, and token tracking.
"""

import hashlib
from collections.abc import AsyncGenerator
from typing import TypeVar

import structlog
from pydantic import BaseModel

from cartoonmind.application.interfaces.llm import IModelGateway
from cartoonmind.application.model_gateway.cache import IGatewayCache
from cartoonmind.application.model_gateway.models import LLMRequest, TokenUsage
from cartoonmind.application.model_gateway.providers.base_provider import (
    IBaseLLMProvider,
)
from cartoonmind.application.model_gateway.rate_limiter import RateLimiter
from cartoonmind.application.model_gateway.registry import ProviderRegistry
from cartoonmind.application.model_gateway.router import ModelRouter
from cartoonmind.application.model_gateway.token_counter import TokenCounter
from cartoonmind.domain.models import ConversationMessage, ConversationRole

logger = structlog.get_logger()
T = TypeVar("T", bound=BaseModel)


class ModelGateway(IModelGateway):
    """Concrete Model Gateway executing LLM flights using registries and routers."""

    def __init__(
        self,
        router: ModelRouter,
        registry: ProviderRegistry,
        cache: IGatewayCache,
        rate_limiter: RateLimiter,
        token_counter: TokenCounter,
        fallback_provider: IBaseLLMProvider | None = None,
    ) -> None:
        """Initializes components.

        Args:
            router: Model routing engine.
            registry: Provider client registry.
            cache: Cache store interface.
            rate_limiter: Rate limit check helper.
            token_counter: Token tracking aggregator.
            fallback_provider: Optional fallback provider instance.
        """
        self.router = router
        self.registry = registry
        self.cache = cache
        self.rate_limiter = rate_limiter
        self.token_counter = token_counter
        self.fallback_provider = fallback_provider
        self.last_provider_used: str = "GoogleProvider"

    def _get_fallback_provider(self) -> IBaseLLMProvider:
        """Lazily instantiates or retrieves the fallback mock provider."""
        if self.fallback_provider is not None:
            return self.fallback_provider
        from cartoonmind.application.model_gateway.providers import (
            local_mock_provider as mock_mod,
        )

        mock_inst: IBaseLLMProvider = mock_mod.LocalMockProvider()
        return mock_inst

    def _detect_task(self, messages: list[ConversationMessage]) -> str:
        """Heuristically detects active task context from prompt contents.

        Args:
            messages: List of prompt messages.

        Returns:
            str: Task name identifier string.
        """
        for msg in messages:
            if "Principal AI Planner" in msg.content:
                return "planner"
            if "Evaluat" in msg.content:
                return "evaluator"
            if "Guardrail" in msg.content:
                return "guardrails"
        return "generator"

    async def generate_chat_completion(
        self,
        messages: list[ConversationMessage],
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> ConversationMessage:
        """Executes text completions.

        Args:
            messages: Prompt messages history structure.
            temperature: Response variance parameter.
            max_tokens: Output limit parameter.

        Returns:
            ConversationMessage: Model generated completion.
        """
        task = self._detect_task(messages)
        route = self.router.get_route_config(task)

        provider = self.registry.get(route["provider"])
        if not provider:
            logger.warning(
                "Provider unavailable. Switching to LocalMockProvider.",
                provider=route["provider"],
            )
            provider = self._get_fallback_provider()

        # 1. Cache Hash Key Generation
        prompt_content = "".join([m.content for m in messages])
        cache_key = hashlib.sha256(prompt_content.encode("utf-8")).hexdigest()

        # 2. Check Cache
        cached_response = await self.cache.get(cache_key)
        if cached_response:
            self.token_counter.record_usage(cached_response.usage)
            return ConversationMessage(
                role=ConversationRole.ASSISTANT,
                content=cached_response.content,
            )

        # 3. Enforce Rate Limiter Limits
        prompt_token_est = len(prompt_content) // 4
        await self.rate_limiter.acquire(token_estimate=prompt_token_est)

        # 4. Map parameters to standardized request envelope
        req = LLMRequest(
            messages=messages,
            model_name=route["model"],
            temperature=temperature,
            max_output_tokens=max_tokens,
            timeout_seconds=30.0,
        )

        # 5. Call provider with automatic fallback
        try:
            response = await provider.chat(req)
            self.last_provider_used = (
                "GoogleProvider"
                if route["provider"] == "google"
                else "LocalMockProvider"
            )
        except Exception as e:
            logger.warning(
                "Provider unavailable. Switching to LocalMockProvider.",
                error=str(e),
            )
            fallback = self._get_fallback_provider()
            response = await fallback.chat(req)
            self.last_provider_used = "LocalMockProvider"

        # 6. Save in cache
        await self.cache.set(cache_key, response, ttl_seconds=300)

        # 7. Count token metrics
        self.token_counter.record_usage(response.usage)

        return ConversationMessage(
            role=ConversationRole.ASSISTANT,
            content=response.content,
        )

    async def generate_structured_output(
        self,
        prompt: str,
        response_schema: type[T],
    ) -> T:
        """Executes structured generations matching schema schemas.

        Args:
            prompt: Text prompt input string.
            response_schema: Validation Pydantic target subclass.

        Returns:
            T: Instantiated schema model.
        """
        route = self.router.get_route_config("planner")
        provider = self.registry.get(route["provider"])
        if not provider:
            logger.warning(
                "Provider unavailable. Switching to LocalMockProvider.",
                provider=route["provider"],
            )
            provider = self._get_fallback_provider()

        # Enforce Rate Limiter Limits
        prompt_token_est = len(prompt) // 4
        await self.rate_limiter.acquire(token_estimate=prompt_token_est)

        req = LLMRequest(
            messages=[ConversationMessage(role=ConversationRole.USER, content=prompt)],
            model_name=route["model"],
            temperature=0.0,
            json_mode=True,
        )

        try:
            res = await provider.structured_output(req, response_schema)
            self.last_provider_used = (
                "GoogleProvider"
                if route["provider"] == "google"
                else "LocalMockProvider"
            )
            return res
        except Exception as e:
            logger.warning(
                "Provider unavailable. Switching to LocalMockProvider.",
                error=str(e),
            )
            fallback = self._get_fallback_provider()
            self.last_provider_used = "LocalMockProvider"
            return await fallback.structured_output(req, response_schema)

    async def stream_chat_completion(
        self,
        messages: list[ConversationMessage],
        temperature: float = 0.2,
    ) -> AsyncGenerator[str]:
        """Streams completion tokens from provider models.

        Args:
            messages: Prompt messages history.
            temperature: Response variance parameter.

        Yields:
            str: incremental output fragment.
        """
        task = self._detect_task(messages)
        route = self.router.get_route_config(task)

        provider = self.registry.get(route["provider"])
        if not provider:
            logger.warning(
                "Provider unavailable. Switching to LocalMockProvider.",
                provider=route["provider"],
            )
            provider = self._get_fallback_provider()

        # Enforce Rate Limiter Limits
        await self.rate_limiter.acquire()

        req = LLMRequest(
            messages=messages,
            model_name=route["model"],
            temperature=temperature,
        )

        try:
            async for chunk in provider.stream(req):
                yield chunk
        except Exception as e:
            logger.warning(
                "Provider unavailable. Switching to LocalMockProvider.",
                error=str(e),
            )
            fallback = self._get_fallback_provider()
            async for chunk in fallback.stream(req):
                yield chunk

    async def count_tokens(self, text: str) -> int:
        """Estimates token sizes in text payload prompts.

        Args:
            text: Text prompt string.

        Returns:
            int: Token count size estimation.
        """
        # Stand-in estimation: approx 4 characters per token
        token_count = max(1, len(text) // 4)
        # Update running stats
        self.token_counter.record_usage(
            TokenUsage(prompt_tokens=token_count, total_tokens=token_count)
        )
        return token_count

    async def close(self) -> None:
        """Asynchronously closes all registered provider connections."""
        logger.info("Closing ModelGateway registered providers...")
        for provider in self.registry.list_providers().values():
            if hasattr(provider, "close"):
                await provider.close()
