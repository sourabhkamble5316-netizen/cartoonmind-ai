"""Embedding package index.

Exposes routers, provider registries, batchers, caches, and concrete
service coordinators.
"""

from cartoonmind.application.embedding.embedding_batcher import EmbeddingBatcher
from cartoonmind.application.embedding.embedding_cache import (
    IEmbeddingCache,
    MemoryEmbeddingCache,
)
from cartoonmind.application.embedding.embedding_models import (
    EmbeddingMetadata,
    EmbeddingRequest,
    EmbeddingResponse,
    EmbeddingVector,
)
from cartoonmind.application.embedding.embedding_provider import (
    GoogleEmbeddingProvider,
    IEmbeddingProvider,
)
from cartoonmind.application.embedding.embedding_registry import EmbeddingRegistry
from cartoonmind.application.embedding.embedding_router import EmbeddingRouter
from cartoonmind.application.embedding.embedding_service import EmbeddingService
from cartoonmind.application.embedding.exceptions import (
    BatchGenerationException,
    EmbeddingException,
    NormalizationException,
    ProviderTimeoutException,
)

__all__ = [
    # Services & Router
    "EmbeddingService",
    "EmbeddingRouter",
    # Providers & Registries
    "EmbeddingRegistry",
    "IEmbeddingProvider",
    "GoogleEmbeddingProvider",
    # Caches & Batchers
    "EmbeddingBatcher",
    "IEmbeddingCache",
    "MemoryEmbeddingCache",
    # Models
    "EmbeddingRequest",
    "EmbeddingResponse",
    "EmbeddingVector",
    "EmbeddingMetadata",
    # Exceptions
    "EmbeddingException",
    "BatchGenerationException",
    "ProviderTimeoutException",
    "NormalizationException",
]
"""Mock handle mapping references during module evaluations."""


class EmbeddingServiceRef:
    pass
