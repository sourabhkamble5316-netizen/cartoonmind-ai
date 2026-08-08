"""Abstract Transcript Provider interface (Port).

Defines the contract for extracting raw timestamped transcript entries.
"""

from abc import ABC, abstractmethod
from typing import Any

from cartoonmind.domain.models import VideoId


class ITranscriptProvider(ABC):
    """Abstract Port for caption and audio transcription providers."""

    @abstractmethod
    async def fetch_transcript(
        self, video_id: VideoId, options: dict[str, Any] | None = None
    ) -> list[dict[str, Any]] | None:
        """Attempts transcript extraction for a video.

        Args:
            video_id: Domain video identifier.
            options: Provider configuration options.

        Returns:
            list[dict[str, Any]] | None: List of timestamped text dictionaries
                ({'text': str, 'start_seconds': float, 'end_seconds': float}),
                or None if transcript is unavailable from this provider.
        """
        pass

    @abstractmethod
    def supports_language(self, language_code: str) -> bool:
        """Checks if provider supports given language.

        Args:
            language_code: ISO language code (e.g. 'en').

        Returns:
            bool: True if language is supported.
        """
        pass
