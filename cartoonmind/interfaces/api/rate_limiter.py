"""In-Memory Rate Limiter default implementation.

Stores request timestamps in local collections mapping windows.
"""

import time
from collections import defaultdict

from cartoonmind.application.interfaces.rate_limiter import IRateLimiter


class InMemoryRateLimiter(IRateLimiter):
    """In-memory request throttling registry."""

    def __init__(self) -> None:
        """Initializes storage dictionaries."""
        self._requests: dict[str, list[float]] = defaultdict(list)

    async def is_allowed(
        self,
        key: str,
        limit: int,
        window_seconds: int,
    ) -> bool:
        """Throttles requests based on sliding window logs.

        Args:
            key: Throttle category context identifier.
            limit: Maximum requests allowed.
            window_seconds: Timing window size.

        Returns:
            bool: True if allowed, False if throttled.
        """
        now = time.time()
        cutoff = now - window_seconds

        # Prune expired timestamps
        self._requests[key] = [t for t in self._requests[key] if t > cutoff]

        if len(self._requests[key]) >= limit:
            return False

        self._requests[key].append(now)
        return True
