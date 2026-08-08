"""Provider Registry.

Provides mechanisms to register and query active LLM provider adapters.
"""

import structlog

from cartoonmind.application.model_gateway.providers.base_provider import (
    IBaseLLMProvider,
)

logger = structlog.get_logger()


class ProviderRegistry:
    """Registry maintaining active provider adapter mappings (e.g. google)."""

    def __init__(self) -> None:
        """Initializes internally."""
        self._providers: dict[str, IBaseLLMProvider] = {}

    def register(self, name: str, provider: IBaseLLMProvider) -> None:
        """Saves a provider connection client instance.

        Args:
            name: Target identifier key (e.g. 'google').
            provider: Concrete provider adapter instance.
        """
        logger.debug("Registering LLM provider client connection", name=name)
        self._providers[name] = provider

    def get(self, name: str) -> IBaseLLMProvider | None:
        """Resolves target provider client.

        Args:
            name: Provider key identifier.

        Returns:
            IBaseLLMProvider: Provider instance, or None if missing.
        """
        return self._providers.get(name)

    def list_providers(self) -> dict[str, IBaseLLMProvider]:
        """Returns all registered providers dict mapping."""
        return self._providers.copy()
