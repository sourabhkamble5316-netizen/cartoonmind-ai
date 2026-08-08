"""TranscriptExtractor orchestrator service.

Delegates transcript extraction across registered providers in priority order.
"""

from typing import Any

import structlog

from cartoonmind.application.interfaces.transcript_provider import ITranscriptProvider
from cartoonmind.domain.models import VideoId

logger = structlog.get_logger()


class TranscriptExtractor:
    """Orchestrator for managing multi-provider transcript extraction."""

    def __init__(self, providers: list[ITranscriptProvider]) -> None:
        """Initializes orchestrator with ordered transcript providers.

        Args:
            providers: Ordered list of ITranscriptProvider instances.
        """
        self.providers = providers

    async def extract_transcript(
        self, video_id: VideoId, options: dict[str, Any] | None = None
    ) -> tuple[list[dict[str, Any]], str]:
        """Extracts transcript text entries using available provider sequence.

        Args:
            video_id: Target Video domain identifier.
            options: Optional extraction flags.

        Returns:
            tuple[list[dict[str, Any]], str]: Snippet dicts and provider name.
        """
        vid_str = video_id.value
        logger.info(
            "TranscriptExtractor flight started",
            video_id=vid_str,
            provider_count=len(self.providers),
        )

        for provider in self.providers:
            provider_name = provider.__class__.__name__
            try:
                snippets = await provider.fetch_transcript(video_id, options=options)
                if snippets:
                    logger.info(
                        "Transcript extraction succeeded",
                        video_id=vid_str,
                        provider=provider_name,
                        snippet_count=len(snippets),
                    )
                    return snippets, provider_name
            except Exception as e:
                logger.warning(
                    "Transcript provider failed. Trying next fallback...",
                    video_id=vid_str,
                    provider=provider_name,
                    error=str(e),
                )

        logger.warning(
            "No transcript captions available for video",
            video_id=vid_str,
        )
        msg = f"No transcript captions available for video {vid_str}."
        raise RuntimeError(msg)
