"""Abstract Rate Limiter Interface (Port).

Defines the contract for validating incoming request quotas.
"""

from abc import ABC, abstractmethod


class IRateLimiter(ABC):
    """Abstract port for verifying client rate limits."""

    @abstractmethod
    async def is_allowed(
        self,
        key: str,
        limit: int,
        window_seconds: int,
    ) -> bool:
        """Determines if the request is permitted under the current quota.

        Args:
            key: Rate limiting bucket key identifier.
            limit: Maximum requests allowed within window.
            window_seconds: Timing window size in seconds.

        Returns:
            bool: True if allowed, False if exceeded.
        """
        pass
