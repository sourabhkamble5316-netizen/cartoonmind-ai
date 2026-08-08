"""Embedding Provider Interface.

Defines the contract for concrete vector representation adapters and provides
the GoogleEmbeddingProvider implementation.
"""

import asyncio
import time
from abc import ABC, abstractmethod
from typing import Any

import structlog
from google.genai import types

from cartoonmind.application.common.google_config import (
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_MAX_RETRIES,
    INITIAL_RETRY_BACKOFF_SECONDS,
    MAX_BATCH_SIZE,
    MAX_CONCURRENCY,
)
from cartoonmind.application.common.resilience import AsyncRetryPolicy, CircuitBreaker
from cartoonmind.application.common.tracing import correlation_id_var, request_id_var
from cartoonmind.infrastructure.google.client_factory import GoogleClientFactory

logger = structlog.get_logger()


class ObservableList(list[Any]):
    """Metadata-enriched list wrapper to pass observability details."""

    def __init__(
        self, items: list[Any], metadata: dict[str, Any] | None = None
    ) -> None:
        super().__init__(items)
        self.metadata = metadata or {}


class IEmbeddingProvider(ABC):
    """Abstract interface contract representing vector embedding API endpoints."""

    @abstractmethod
    async def embed_query(self, text: str, model: str) -> list[float]:
        """Generates float coordinates for a query prompt.

        Args:
            text: Query search text.
            model: Target model name.

        Returns:
            list[float]: Coordinate weights vector.
        """
        pass

    @abstractmethod
    async def embed_documents(self, texts: list[str], model: str) -> list[list[float]]:
        """Generates float coordinates lists for collections of documents.

        Args:
            texts: Set of raw text chunks.
            model: Target model name.

        Returns:
            list[list[float]]: Set of coordinate weights.
        """
        pass

    @abstractmethod
    async def embed_batch(self, texts: list[str], model: str) -> list[list[float]]:
        """Slices and runs batch embeddings generations.

        Args:
            texts: Set of raw text chunks.
            model: Target model name.

        Returns:
            list[list[float]]: Set of coordinate weights.
        """
        pass


class GoogleEmbeddingProvider(IEmbeddingProvider):
    """Google Gemini Embedding API Client Provider Adapter."""

    def __init__(self, api_key: str, client_factory: Any = None) -> None:
        """Initializes with key credentials settings.

        Args:
            api_key: Target Google API key.
            client_factory: Optional shared client factory connection pool.
        """
        self._api_key = api_key
        self._client_factory = client_factory or GoogleClientFactory(api_key)
        self._circuit_breaker = CircuitBreaker()
        self._retry_policy = AsyncRetryPolicy(
            self._circuit_breaker,
            max_retries=DEFAULT_MAX_RETRIES,
            initial_backoff=INITIAL_RETRY_BACKOFF_SECONDS,
        )

    async def embed_query(self, text: str, model: str) -> list[float]:
        """Generates float coordinates for query text."""
        request_id = request_id_var.get()
        correlation_id = correlation_id_var.get()

        logger.info(
            "GoogleEmbeddingProvider query embedding triggered",
            model=model,
            request_id=request_id,
            correlation_id=correlation_id,
        )

        client = self._client_factory.get_client(timeout_ms=30000)

        # RETRIEVAL_QUERY task type optimized for search queries query side
        config = types.EmbedContentConfig(task_type="RETRIEVAL_QUERY")

        execution_meta = {"retries": 0}
        start_time = time.time()

        async def _call_api() -> Any:
            return await client.aio.models.embed_content(
                model=model,
                contents=text,
                config=config,
            )

        response = await self._retry_policy.execute(
            _call_api, execution_meta=execution_meta
        )

        latency = time.time() - start_time

        if not response.embeddings or not response.embeddings[0].values:
            raise ValueError("No embedding values returned by the API.")

        values = response.embeddings[0].values
        meta = {
            "provider_name": "google",
            "model_name": model,
            "embedding_dimensions": len(values),
            "latency_seconds": latency,
            "retry_count": execution_meta["retries"],
            "request_id": request_id,
            "correlation_id": correlation_id,
        }

        return ObservableList(values, metadata=meta)

    async def embed_documents(self, texts: list[str], model: str) -> list[list[float]]:
        """Generates float coordinates for multiple text items."""
        request_id = request_id_var.get()
        correlation_id = correlation_id_var.get()

        logger.info(
            "GoogleEmbeddingProvider documents embedding triggered",
            model=model,
            count=len(texts),
            request_id=request_id,
            correlation_id=correlation_id,
        )

        if not texts:
            return ObservableList([])

        client = self._client_factory.get_client(timeout_ms=60000)

        # Wrapped mapping to treat inputs explicitly to prevent batching errors
        formatted_contents: list[Any] = [
            types.Content(parts=[types.Part.from_text(text=s)]) for s in texts
        ]

        # RETRIEVAL_DOCUMENT task type optimized for storage documents database side
        config = types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")

        execution_meta = {"retries": 0}
        start_time = time.time()

        async def _call_api() -> Any:
            return await client.aio.models.embed_content(
                model=model,
                contents=formatted_contents,
                config=config,
            )

        response = await self._retry_policy.execute(
            _call_api, execution_meta=execution_meta
        )

        latency = time.time() - start_time

        if not response.embeddings:
            raise ValueError("No embeddings returned by the API.")

        vectors = [emb.values for emb in response.embeddings]
        dim = len(vectors[0]) if vectors else 0

        meta = {
            "provider_name": "google",
            "model_name": model,
            "embedding_dimensions": dim,
            "latency_seconds": latency,
            "retry_count": execution_meta["retries"],
            "request_id": request_id,
            "correlation_id": correlation_id,
        }

        return ObservableList(vectors, metadata=meta)

    async def embed_batch(self, texts: list[str], model: str) -> list[list[float]]:
        """Slices and runs concurrent batch embeddings generations."""
        request_id = request_id_var.get()
        correlation_id = correlation_id_var.get()

        logger.info(
            "GoogleEmbeddingProvider batch embedding triggered",
            model=model,
            count=len(texts),
            request_id=request_id,
            correlation_id=correlation_id,
        )

        if not texts:
            return ObservableList([])

        # 1. Slice inputs into batches
        batches = [
            texts[i : i + MAX_BATCH_SIZE] for i in range(0, len(texts), MAX_BATCH_SIZE)
        ]

        semaphore = asyncio.Semaphore(MAX_CONCURRENCY)
        results: list[Any] = [None] * len(batches)

        async def embed_chunk_with_semaphore(index: int, chunk: list[str]) -> None:
            async with semaphore:
                logger.debug(
                    "Executing concurrent embedding batch flight",
                    batch_index=index,
                    size=len(chunk),
                )
                res = await self.embed_documents(chunk, model=model)
                results[index] = res

        tasks = [
            embed_chunk_with_semaphore(idx, batch) for idx, batch in enumerate(batches)
        ]

        start_time = time.time()
        await asyncio.gather(*tasks)
        latency = time.time() - start_time

        flat_results: list[list[float]] = []
        total_retries = 0

        for batch_res in results:
            if batch_res is None:
                raise ValueError("One of the embedding batches failed to generate.")
            flat_results.extend(batch_res)
            total_retries += getattr(batch_res, "metadata", {}).get("retry_count", 0)

        dim = len(flat_results[0]) if flat_results else 0

        meta = {
            "provider_name": "google",
            "model_name": model,
            "embedding_dimensions": dim,
            "latency_seconds": latency,
            "retry_count": total_retries,
            "request_id": request_id,
            "correlation_id": correlation_id,
        }

        return ObservableList(flat_results, metadata=meta)

    async def health(self) -> bool:
        """Asynchronously checks Google API Embedding connectivity."""
        try:
            client = self._client_factory.get_client(timeout_ms=5000)
            await client.aio.models.embed_content(
                model=DEFAULT_EMBEDDING_MODEL,
                contents="Health check",
            )
            return True
        except Exception as e:
            logger.warning("GoogleEmbeddingProvider health check failed", error=str(e))
            return False

    async def close(self) -> None:
        """Gracefully releases provider factory resources."""
        logger.info("Closing GoogleEmbeddingProvider resources...")
        await self._client_factory.close()
