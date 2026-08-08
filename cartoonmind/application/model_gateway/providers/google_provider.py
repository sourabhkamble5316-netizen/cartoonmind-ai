"""Google Gemini API Provider.

Fulfills the IBaseLLMProvider interface mapping requests to the Google GenAI SDK.
"""

import time
from collections.abc import AsyncGenerator
from typing import Any, TypeVar

import structlog
from google import genai
from google.genai import types
from pydantic import BaseModel

from cartoonmind.application.common.google_config import (
    DEFAULT_LLM_MODEL,
    DEFAULT_MAX_RETRIES,
    INITIAL_RETRY_BACKOFF_SECONDS,
)
from cartoonmind.application.common.metrics import TokenUsage
from cartoonmind.application.common.resilience import AsyncRetryPolicy, CircuitBreaker
from cartoonmind.application.common.tracing import correlation_id_var, request_id_var
from cartoonmind.application.model_gateway.exceptions import (
    ProviderUnavailableException,
)
from cartoonmind.application.model_gateway.models import LLMRequest, LLMResponse
from cartoonmind.application.model_gateway.providers.base_provider import (
    IBaseLLMProvider,
)
from cartoonmind.domain.models import ConversationMessage
from cartoonmind.infrastructure.google.client_factory import GoogleClientFactory

logger = structlog.get_logger()
T = TypeVar("T", bound=BaseModel)


class GoogleProvider(IBaseLLMProvider):
    """Google Gemini LLM Provider Client Adapter."""

    def __init__(self, api_key: str, client_factory: Any = None) -> None:
        """Initializes with key credentials and optional client factory.

        Args:
            api_key: Target Google API key credentials.
            client_factory: Shared ClientFactory instance.
        """
        self._api_key = api_key
        self._client_factory = client_factory or GoogleClientFactory(api_key)
        self._circuit_breaker = CircuitBreaker()
        self._retry_policy = AsyncRetryPolicy(
            self._circuit_breaker,
            max_retries=DEFAULT_MAX_RETRIES,
            initial_backoff=INITIAL_RETRY_BACKOFF_SECONDS,
        )

    def _get_client(self, request: LLMRequest) -> genai.Client:
        """Gets client from factory."""
        timeout_ms = int(request.timeout_seconds * 1000)
        return self._client_factory.get_client(timeout_ms)

    def _build_config(
        self,
        request: LLMRequest,
        system_instruction: str | None = None,
        response_schema: type[T] | None = None,
    ) -> types.GenerateContentConfig:
        """Constructs a complete GenerateContentConfig object for the request."""
        mime_type = "application/json" if request.json_mode else None

        # Build GenerateContentConfig including only supplied optional parameters
        config_kwargs: dict[str, Any] = {
            "temperature": request.temperature,
            "max_output_tokens": request.max_output_tokens,
            "response_mime_type": mime_type,
            "system_instruction": system_instruction,
        }

        if request.top_p is not None:
            config_kwargs["top_p"] = request.top_p
        if request.top_k is not None:
            config_kwargs["top_k"] = request.top_k
        if response_schema is not None:
            config_kwargs["response_schema"] = response_schema
        if request.tools is not None:
            config_kwargs["tools"] = request.tools
        if request.tool_config is not None:
            config_kwargs["tool_config"] = request.tool_config

        return types.GenerateContentConfig(**config_kwargs)

    def _map_messages(self, request: LLMRequest) -> tuple[list[Any], str | None]:
        """Maps LLMRequest messages to google-genai Content structures."""
        contents = []
        system_instruction = None

        for msg in request.messages:
            if msg.role.value == "system":
                system_instruction = msg.content
                continue

            parts = self._map_message_parts(msg)
            role = "user" if msg.role.value == "user" else "model"

            contents.append(types.Content(role=role, parts=parts))

        return contents, system_instruction

    def _map_message_parts(self, message: ConversationMessage) -> list[types.Part]:
        """Maps a ConversationMessage to a list of types.Part objects."""
        parts = []
        # Structure ready for future multimodal parts (images, pdfs, audio, video)
        parts.append(types.Part.from_text(text=message.content))
        return parts

    async def chat(self, request: LLMRequest) -> LLMResponse:
        """Invokes chat completions via Google Gemini APIs."""
        request_id = request_id_var.get()
        correlation_id = correlation_id_var.get()

        logger.info(
            "GoogleProvider preparing completion flight request",
            model=request.model_name,
            request_id=request_id,
            correlation_id=correlation_id,
        )

        contents, system_instruction = self._map_messages(request)
        config = self._build_config(request, system_instruction=system_instruction)
        client = self._get_client(request)

        execution_meta = {"retries": 0}
        start_time = time.time()

        async def _call_api() -> Any:
            return await client.aio.models.generate_content(
                model=request.model_name,
                contents=contents,
                config=config,
            )

        try:
            response = await self._retry_policy.execute(
                _call_api, execution_meta=execution_meta
            )
        except Exception as e:
            err_msg = str(e)
            if (
                "429" in err_msg
                or "RESOURCE_EXHAUSTED" in err_msg
                or "quota" in err_msg.lower()
            ):
                logger.warning(
                    "Google API rate limit or quota exhausted", error=err_msg
                )
                raise ProviderUnavailableException(
                    f"Google API quota exhausted: {err_msg}"
                ) from e
            raise e

        latency = time.time() - start_time

        usage = TokenUsage()
        if response.usage_metadata:
            usage = TokenUsage(
                prompt_tokens=response.usage_metadata.prompt_token_count or 0,
                completion_tokens=response.usage_metadata.candidates_token_count or 0,
                cached_tokens=getattr(
                    response.usage_metadata, "cached_content_token_count", 0
                )
                or 0,
                total_tokens=response.usage_metadata.total_token_count or 0,
            )

        finish_reason = "unknown"
        if response.candidates:
            finish_reason = response.candidates[0].finish_reason.name

        raw_response = {
            "finish_reason": finish_reason,
            "request_id": request_id,
            "correlation_id": correlation_id,
            "latency_seconds": latency,
            "retry_count": execution_meta["retries"],
            "response_id": getattr(response, "response_id", None),
        }

        return LLMResponse(
            content=response.text or "",
            model_name=request.model_name,
            provider_name="google",
            usage=usage,
            raw_response=raw_response,
        )

    async def stream(self, request: LLMRequest) -> AsyncGenerator[str]:
        """Invokes streaming query chunks."""
        request_id = request_id_var.get()
        correlation_id = correlation_id_var.get()

        logger.info(
            "GoogleProvider preparing stream flight request",
            model=request.model_name,
            request_id=request_id,
            correlation_id=correlation_id,
        )

        contents, system_instruction = self._map_messages(request)
        config = self._build_config(request, system_instruction=system_instruction)
        client = self._get_client(request)

        execution_meta = {"retries": 0}

        async def _init_stream() -> Any:
            return await client.aio.models.generate_content_stream(
                model=request.model_name,
                contents=contents,
                config=config,
            )

        try:
            response = await self._retry_policy.execute(
                _init_stream, execution_meta=execution_meta
            )
            async for chunk in response:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            err_msg = str(e)
            if (
                "429" in err_msg
                or "RESOURCE_EXHAUSTED" in err_msg
                or "quota" in err_msg.lower()
            ):
                logger.warning(
                    "Google API rate limit or quota exhausted", error=err_msg
                )
                raise ProviderUnavailableException(
                    f"Google API quota exhausted: {err_msg}"
                ) from e
            raise e

    async def structured_output(
        self, request: LLMRequest, response_schema: type[T]
    ) -> T:
        """Invokes structured schema generations."""
        request_id = request_id_var.get()
        correlation_id = correlation_id_var.get()

        logger.info(
            "GoogleProvider preparing structured flight request",
            model=request.model_name,
            request_id=request_id,
            correlation_id=correlation_id,
        )

        contents, system_instruction = self._map_messages(request)
        config = self._build_config(
            request,
            system_instruction=system_instruction,
            response_schema=response_schema,
        )
        client = self._get_client(request)

        execution_meta = {"retries": 0}

        async def _call_api() -> Any:
            return await client.aio.models.generate_content(
                model=request.model_name,
                contents=contents,
                config=config,
            )

        response = await self._retry_policy.execute(
            _call_api, execution_meta=execution_meta
        )

        if not response.text:
            raise ValueError(
                "Empty response text returned by structured output request."
            )

        return response_schema.model_validate_json(response.text)

    async def health(self) -> bool:
        """Asynchronously checks Google API LLM connectivity."""
        try:
            client = self._client_factory.get_client(timeout_ms=5000)
            await client.aio.models.count_tokens(
                model=DEFAULT_LLM_MODEL,
                contents="Health check",
            )
            return True
        except Exception as e:
            logger.warning("GoogleProvider health check failed", error=str(e))
            return False

    async def close(self) -> None:
        """Gracefully releases provider factory resources."""
        logger.info("Closing GoogleProvider resources...")
        await self._client_factory.close()
