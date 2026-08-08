"""Model Gateway package index.

Exposes routers, provider registries, token accounting counters, rate limiters,
caches, and concrete adapters.
"""

from cartoonmind.application.model_gateway.cache import (
    IGatewayCache,
    MemoryGatewayCache,
)
from cartoonmind.application.model_gateway.exceptions import (
    ModelGatewayException,
    ProviderUnavailableException,
    RateLimitExceededException,
    ResponseValidationException,
    TokenLimitExceededException,
)
from cartoonmind.application.model_gateway.model_gateway import ModelGateway
from cartoonmind.application.model_gateway.models import (
    LLMRequest,
    LLMResponse,
    TokenUsage,
)
from cartoonmind.application.model_gateway.providers.base_provider import (
    IBaseLLMProvider,
)
from cartoonmind.application.model_gateway.providers.google_provider import (
    GoogleProvider,
)
from cartoonmind.application.model_gateway.providers.local_mock_provider import (
    LocalMockProvider,
)
from cartoonmind.application.model_gateway.rate_limiter import RateLimiter
from cartoonmind.application.model_gateway.registry import ProviderRegistry
from cartoonmind.application.model_gateway.router import ModelRouter
from cartoonmind.application.model_gateway.token_counter import TokenCounter

__all__ = [
    # Gateway & Router
    "ModelGateway",
    "ModelRouter",
    # Providers & Registries
    "ProviderRegistry",
    "IBaseLLMProvider",
    "GoogleProvider",
    "LocalMockProvider",
    # Accounting, Limits, Caches
    "TokenCounter",
    "RateLimiter",
    "IGatewayCache",
    "MemoryGatewayCache",
    # Schemas
    "TokenUsage",
    "LLMRequest",
    "LLMResponse",
    # Exceptions
    "ModelGatewayException",
    "RateLimitExceededException",
    "ProviderUnavailableException",
    "ResponseValidationException",
    "TokenLimitExceededException",
]
