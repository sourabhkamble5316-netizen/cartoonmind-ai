"""Abstract Target Discovery Service interface (Port).

Defines the contract for validating YouTube targets and resolving them.
"""

from abc import ABC, abstractmethod
from typing import Any

from cartoonmind.domain.models import Video


class IDiscoveryService(ABC):
    """Abstract Port for target discovery and resolution."""

    @abstractmethod
    def validate_target_url(self, target_url: str) -> bool:
        """Validates target URL format, host origin, and safety guardrails.

        Args:
            target_url: Source target URL string.

        Returns:
            bool: True if URL is a valid supported YouTube resource, False otherwise.
        """
        pass

    @abstractmethod
    async def resolve_target(
        self, target_url: str, options: dict[str, Any] | None = None
    ) -> list[Video]:
        """Resolves target URL (video, playlist, Shorts, channel) into domain Videos.

        Args:
            target_url: Validated YouTube target URL string.
            options: Optional configuration flags (e.g. max limits).

        Returns:
            list[Video]: Discovered Video domain objects ready for processing.
        """
        pass
