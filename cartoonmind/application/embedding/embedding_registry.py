"""Embedding Provider Registry.

Registers and resolves instantiated vector representation providers.
"""

import structlog

from cartoonmind.application.embedding.embedding_provider import IEmbeddingProvider

logger = structlog.get_logger()


class EmbeddingRegistry:
    """Registry maintaining active vector embedding provider adapters mapping."""

    def __init__(self) -> None:
        """Initializes internally."""
        self._providers: dict[str, IEmbeddingProvider] = {}

    def register(self, name: str, provider: IEmbeddingProvider) -> None:
        """Saves provider adapter instances.

        Args:
            name: Target identifier key (e.g. 'google').
            provider: Concrete provider adapter instance.
        """
        logger.debug("Registering embedding provider client adapter", name=name)
        self._providers[name] = provider

    def get(self, name: str) -> IEmbeddingProvider | None:
        """Resolves target provider.

        Args:
            name: Provider key identifier.

        Returns:
            IEmbeddingProvider: Provider instance, or None if missing.
        """
        return self._providers.get(name)
