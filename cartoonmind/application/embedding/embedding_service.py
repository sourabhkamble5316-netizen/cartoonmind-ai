"""Embedding Service Coordinator.

Implements IEmbeddingService port orchestrating embedding router mapping,
registries, TTL caching, duplicate prevention, and batched generations.
"""

import hashlib
from typing import Any

import structlog

from cartoonmind.application.common import DEFAULT_BATCH_SIZE, DEFAULT_EMBEDDING_TTL
from cartoonmind.application.embedding.embedding_batcher import EmbeddingBatcher
from cartoonmind.application.embedding.embedding_cache import IEmbeddingCache
from cartoonmind.application.embedding.embedding_models import EmbeddingVector
from cartoonmind.application.embedding.embedding_registry import EmbeddingRegistry
from cartoonmind.application.embedding.embedding_router import EmbeddingRouter
from cartoonmind.application.interfaces.embeddings import IEmbeddingService
from cartoonmind.application.model_gateway.exceptions import (
    ProviderUnavailableException,
)

logger = structlog.get_logger()


class EmbeddingService(IEmbeddingService):
    """Central manager coordinating vector generation, caching, and batching."""

    def __init__(
        self,
        router: EmbeddingRouter,
        registry: EmbeddingRegistry,
        cache: IEmbeddingCache,
        batcher: EmbeddingBatcher,
    ) -> None:
        """Initializes with core helper subsystems.

        Args:
            router: Routing rules matching tasks to models.
            registry: Provider client registries.
            cache: Cache store interface.
            batcher: Batch slicing driver.
        """
        self.router = router
        self.registry = registry
        self.cache = cache
        self.batcher = batcher

    async def embed_query(self, query: str) -> list[float]:
        """Generates float coordinates for a query prompt.

        Args:
            query: Input prompt text search query string.

        Returns:
            list[float]: Coordinate weights vector list.
        """
        # 1. Resolve task routing
        route = self.router.get_route_config("retrieval")
        provider = self.registry.get(route["provider"])
        if not provider:
            raise ProviderUnavailableException(
                f"Embedding Provider '{route['provider']}' not registered."
            )

        # 2. Check Cache
        checksum = hashlib.sha256(query.encode("utf-8")).hexdigest()
        cached_vector = await self.cache.get(checksum)
        if cached_vector:
            return cached_vector.values

        # 3. Call Provider (raising NotImplementedError at provider adapter)
        vector = await provider.embed_query(query, route["model"])

        # 4. Save in Cache
        await self.cache.set(
            checksum,
            EmbeddingVector(values=vector),
            ttl_seconds=DEFAULT_EMBEDDING_TTL,
        )

        return vector

    async def embed_documents(self, documents: list[str]) -> list[list[float]]:
        """Generates float coordinates lists for collections of documents.

        Args:
            documents: Set of raw text chunks.

        Returns:
            list[list[float]]: Set of coordinate weights.
        """
        if not documents:
            return []

        # 1. Deduplicate input items to optimize processing costs
        unique_texts = list(set(documents))
        results_map: dict[str, list[float]] = {}
        uncached_texts: list[str] = []

        # 2. Run Cache lookup for unique text hashes
        for text in unique_texts:
            checksum = hashlib.sha256(text.encode("utf-8")).hexdigest()
            cached_val = await self.cache.get(checksum)
            if cached_val:
                results_map[text] = cached_val.values
            else:
                uncached_texts.append(text)

        # 3. Generate vectors for uncached documents
        if uncached_texts:
            route = self.router.get_route_config("retrieval")
            provider = self.registry.get(route["provider"])
            if not provider:
                raise ProviderUnavailableException(
                    f"Embedding Provider '{route['provider']}' not registered."
                )

            vectors_raw = await provider.embed_documents(uncached_texts, route["model"])

            # Store result vectors to cache and local map
            for text, vector in zip(uncached_texts, vectors_raw, strict=True):
                checksum = hashlib.sha256(text.encode("utf-8")).hexdigest()
                await self.cache.set(
                    checksum,
                    EmbeddingVector(values=vector),
                    ttl_seconds=DEFAULT_EMBEDDING_TTL,
                )
                results_map[text] = vector

        # 4. Reconstruct vectors list matching original ordering
        return [results_map[doc] for doc in documents]

    async def batch_embeddings(
        self, documents: list[str], batch_size: int = DEFAULT_BATCH_SIZE
    ) -> list[list[float]]:
        """Slices and runs batch embeddings generations.

        Args:
            documents: Set of raw text chunks.
            batch_size: Slicing count per API request.

        Returns:
            list[list[float]]: Combined list of float vectors.
        """

        # Define the local processing adapter function
        async def process_batch(batch: list[Any]) -> list[Any]:
            # Convert list[Any] to list[str]
            text_batch = [str(item) for item in batch]
            return await self.embed_documents(text_batch)

        # Apply configurable batch size overrides
        self.batcher.batch_size = batch_size

        # Delegate execution sequence to the batcher coordinator
        raw_results = await self.batcher.execute_batched(
            documents,
            process_batch,
        )

        # Cast outputs to list[list[float]] type
        return [list(vec) for vec in raw_results]
