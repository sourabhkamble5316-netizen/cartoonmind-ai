"""Abstract Metadata Provider interface (Port).

Defines the contract for fetching metadata for videos and channels.
"""

from abc import ABC, abstractmethod
from typing import Any

from cartoonmind.domain.models import Channel, Video


class IMetadataProvider(ABC):
    """Abstract Port for video and channel metadata providers."""

    @abstractmethod
    async def extract_metadata(
        self, target_url: str, options: dict[str, Any] | None = None
    ) -> tuple[Channel, list[Video]]:
        """Extracts normalized Channel and Video entities from target resource.

        Args:
            target_url: Source YouTube target URL.
            options: Extraction configuration options.

        Returns:
            tuple[Channel, list[Video]]: Derived domain channel and video list.
        """
        pass
